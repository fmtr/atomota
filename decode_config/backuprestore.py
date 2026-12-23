"""Backup and restore of Tasmota configuration data."""

import json
import os.path
import struct
from decode_config.codec import config_has_settings_header, decrypt_encrypt, get_config_info, get_versionstr
from decode_config.constants import BINARYFILE_MAGIC, SIMULATING, STR_CODING, TASM_FILE_SETTINGS
from decode_config.errors import ExitCode
from decode_config.formats import FileType, get_filetype, get_jsonstr, make_filename
from decode_config.hardware import HARDWARE, Esp
from decode_config.logs import LogType, lineno, log
from decode_config.mapping import mapping2bin
from decode_config.transports.http import push_http
from decode_config.transports.mqtt import push_mqtt
from decode_config import state
def backup(backupfile, backupfileformat, config):
    """
    Create backup file

    @param backupfile:
        Raw backup filename from program args
    @param backupfileformat:
        Backup file format
    @param config: dict
        'encode': encoded config data
        "decode": decoded config data
        "mapping": mapped config data
        'info': dict about config data (see get_config_info())
    """
    def backup_dmp(backup_filename, config):
        # do dmp file write
        with open(backup_filename, "wb") as backupfp:
            backupfp.write(config['encode'])
    def backup_bin(backup_filename, config):
        # do bin file write
        with open(backup_filename, "wb") as backupfp:
            # add tar header for config with driver config files
            if config['header'] is not None:
                header = bytearray(TASM_FILE_SETTINGS.encode() + bytearray(16 - len(TASM_FILE_SETTINGS)))
                struct.pack_into("<H", header, 14, len(config['decode']) + 16)
                backupfp.write(header)
            backupfp.write(config['decode'])
            backupfp.write(struct.pack('<L', BINARYFILE_MAGIC))
    def backup_json(backup_filename, config):
        # do json file write
        with open(backup_filename, "w", encoding=STR_CODING) as backupfp:
            backupfp.write(get_jsonstr(config['groupmapping'], state.ARGS.jsonsort, state.ARGS.jsonindent, state.ARGS.jsoncompact, state.ARGS.jsonheader))

    backups = {
        FileType.DMP.lower():("Tasmota", FileType.DMP, backup_dmp),
        FileType.BIN.lower():("binary", FileType.BIN, backup_bin),
        FileType.JSON.lower():("JSON", FileType.JSON, backup_json)
        }

    # possible extension in filename overrules possible given -t/--backup-type parameter
    _, ext = os.path.splitext(backupfile)
    if ext.lower() == '.'+FileType.BIN.lower():
        backupfileformat = FileType.BIN
    elif ext.lower() == '.'+FileType.DMP.lower():
        backupfileformat = FileType.DMP
    elif ext.lower() == '.'+FileType.JSON.lower():
        backupfileformat = FileType.JSON

    dryrun = ""
    if state.ARGS.dryrun:
        if state.ARGS.verbose:
            log(msg="Do not write backup files for dry run", type_=LogType.INFO)
        dryrun = SIMULATING

    fileformat = None
    if backupfileformat.lower() in backups:
        _backup = backups[backupfileformat.lower()]
        fileformat = _backup[0]
        backup_filename = make_filename(backupfile, _backup[1], config['valuemapping'])
        if state.ARGS.verbose:
            log(msg=f"{dryrun}Writing backup file '{backup_filename}' ({fileformat} format)", type_=LogType.INFO)
        if not state.ARGS.dryrun:
            try:
                _backup[2](backup_filename, config)
            except (OSError, ValueError, TypeError, struct.error) as err:
                log(ExitCode.INTERNAL_ERROR, f"'{backup_filename}' {err}", line=lineno())

    if fileformat is not None and (state.ARGS.verbose or ((state.ARGS.backupfile is not None or state.ARGS.restorefile is not None) and not state.ARGS.output)):
        log(msg=f"{dryrun}Backup successful to '{backup_filename}' ({fileformat} format)", type_=LogType.INFO if state.ARGS.verbose else None)

def restore(restorefile, backupfileformat, config):
    """
    Restore from file

    @param restorefile:
        name of the restore file
    @param backupfileformat:
        Backup file format
    @param config: dict
        'encode': encoded config data
        "decode": decoded config data
        "mapping": mapped config data
        'info': dict about config data (see get_config_info())
    """

    restorefileformat = {'bin': FileType.BIN, 'dmp': FileType.DMP, 'json': FileType.JSON}.get(backupfileformat.lower())
    restorefilename = make_filename(restorefile, restorefileformat, config['valuemapping'])
    filetype = get_filetype(restorefilename)

    def log_restore_result(msg):
        """
        Log a restore result message if verbose or if a restore/backup file is used without output requested
        """
        if state.ARGS.verbose or ((state.ARGS.backupfile is not None or state.ARGS.restorefile is not None) and not state.ARGS.output):
            log(msg=msg, type_=LogType.INFO if state.ARGS.verbose else None)

    def load_restorefile():
        """
        Read restore file and convert it into binary Tasmota config data

        @return:
            tuple of
                binary config data (encrypted) or None if data can't be processed
                JSON data of the restore file or None if the restore file is not a JSON file
        """
        new_encode_cfg = None
        jsonconfig = None

        if filetype == FileType.DMP:
            if state.ARGS.verbose:
                log(msg=f"Reading restore file '{restorefilename}' (Tasmota format)", type_=LogType.INFO)
            try:
                with open(restorefilename, "rb") as restorefp:
                    new_encode_cfg = restorefp.read()
            except OSError as err:
                log(ExitCode.INTERNAL_ERROR, f"'{restorefilename}' {err}", line=lineno())
            # remove tar header if any
            if config_has_settings_header(new_encode_cfg):
                new_encode_cfg = new_encode_cfg[16:]

        elif filetype == FileType.BIN:
            if state.ARGS.verbose:
                log(msg=f"Reading restore file '{restorefilename}' (Binary format)", type_=LogType.INFO)
            try:
                with open(restorefilename, "rb") as restorefp:
                    restorebin = restorefp.read()
            except OSError as err:
                log(ExitCode.INTERNAL_ERROR, f"'{restorefilename}' {err}", line=lineno())
            # remove tar header if any
            if config_has_settings_header(restorebin):
                restorebin = restorebin[16:]
            decode_cfg = None
            header_format = '<L'
            if struct.unpack_from(header_format, restorebin, 0)[0] == BINARYFILE_MAGIC:
                # remove file format identifier (outdated header at the beginning)
                decode_cfg = restorebin[struct.calcsize(header_format):]
            elif struct.unpack_from(header_format, restorebin, len(restorebin)-struct.calcsize(header_format))[0] == BINARYFILE_MAGIC:
                # remove file format identifier (new append format)
                decode_cfg = restorebin[:len(restorebin)-struct.calcsize(header_format)]
            if decode_cfg is not None:
                # process binary to binary config
                new_encode_cfg = decrypt_encrypt(decode_cfg, has_header=(len(decode_cfg) > config['info']['template_size']))

        elif filetype in (FileType.JSON, FileType.INVALID_JSON):
            if state.ARGS.verbose:
                log(msg=f"Reading restore file '{restorefilename}' (JSON format)", type_=LogType.INFO)
            try:
                with open(restorefilename, "r", encoding=STR_CODING) as restorefp:
                    jsonconfig = json.load(restorefp)
            except ValueError as err:
                log(ExitCode.JSON_READ_ERROR, f"File '{restorefilename}' invalid JSON: {err}", line=lineno())
            # process json config to binary config
            new_decode_cfg = mapping2bin(config, jsonconfig, restorefilename)
            new_encode_cfg = decrypt_encrypt(new_decode_cfg, has_header=(len(new_decode_cfg) > config['info']['template_size']))

        elif filetype == FileType.FILE_NOT_FOUND:
            log(ExitCode.FILE_NOT_FOUND, f"File '{restorefilename}' not found", line=lineno())
        elif filetype == FileType.INCOMPLETE_JSON:
            log(ExitCode.JSON_READ_ERROR, f"File '{restorefilename}' incomplete JSON, missing name 'header'", line=lineno())
        elif filetype == FileType.INVALID_BIN:
            log(ExitCode.FILE_READ_ERROR, f"File '{restorefilename}' invalid BIN format", line=lineno())
        else:
            log(ExitCode.FILE_READ_ERROR, f"File '{restorefilename}' unknown error", line=lineno())

        return new_encode_cfg, jsonconfig

    def check_restore_compatibility(new_decode_cfg, jsonconfig):
        """
        Check if the restore data is compatible with the configuration of the source (hardware platform and data version)
        and exit with an error if not

        @param new_decode_cfg:
            binary config data to restore (decrypted)
        @param jsonconfig:
            JSON data of the restore file or None if the restore file is not a JSON file
        """
        restore_source_type = "File" if state.ARGS.filesource is not None else "Device" if state.ARGS.httpsource is not None else "Data"
        restore_source_name = state.ARGS.filesource if state.ARGS.filesource is not None else state.ARGS.httpsource if state.ARGS.httpsource is not None else state.ARGS.mqttsource

        # Platform compatibility check
        if filetype in (FileType.DMP, FileType.BIN):
            new_config_info = get_config_info(new_decode_cfg)
            new_config_version = new_config_info['hardware']
        else:
            try:
                new_config_version = jsonconfig['config_version']
            except (KeyError, TypeError):
                new_config_version = HARDWARE.config_versions.index(Esp.ESP82)
        config_version = config['info']['hardware']
        if config_version != new_config_version:
            log(ExitCode.RESTORE_DATA_ERROR,
                f"Restore data incompatibility: {restore_source_type} '{restore_source_name}' "
                f"hardware is '{HARDWARE.str(config_version)}', "
                f"restore file '{restorefilename}' is for hardware '{HARDWARE.str(new_config_version)}'")

        # Data version compatibility check
        if filetype in (FileType.DMP, FileType.BIN):
            version_new_data = new_config_info['version']
            version_device = config['info']['version']
            if version_device != version_new_data:
                log(ExitCode.RESTORE_DATA_ERROR,
                    f"Restore binary data incompatibility: {restore_source_type} '{restore_source_name}' "
                    f"v'{get_versionstr(version_device)}', restore file '{restorefilename}' v'{get_versionstr(version_new_data)}'")

    def write_restore(new_encode_cfg):
        """
        Write restore data to the source (device by http, device by mqtt or file)

        @param new_encode_cfg:
            binary config data to restore (encrypted)
        """
        dryrun = ""
        error_code = 0
        error_str = ""
        if state.ARGS.dryrun:
            if state.ARGS.verbose:
                log(msg="Configuration data changed but leaving untouched, simulating writes for dry run", type_=LogType.INFO)
            dryrun = SIMULATING

        if state.ARGS.httpsource is not None or state.ARGS.mqttsource is not None:
            # write config direct to device via http or mqtt
            if state.ARGS.httpsource is not None:
                target, push = state.ARGS.httpsource, push_http
            else:
                target, push = state.ARGS.mqttsource, push_mqtt
            if not state.ARGS.dryrun:
                if state.ARGS.verbose:
                    log(msg=f"{dryrun}Push new data to '{target}' using restore file '{restorefilename}'", type_=LogType.INFO)
                error_code, error_str = push(new_encode_cfg)
            if error_code:
                log(ExitCode.UPLOAD_CONFIG_ERROR, f"Config data upload failed - {error_str}", line=lineno())
            else:
                log_restore_result(f"{dryrun}Restore successful to device '{target}' from '{restorefilename}'")

        elif state.ARGS.filesource is not None:
            # write config from a file
            if state.ARGS.verbose:
                log(msg=f"{dryrun}Write new data to file '{state.ARGS.filesource}' using restore file '{restorefilename}'", type_=LogType.INFO)
            if not state.ARGS.dryrun:
                try:
                    with open(state.ARGS.filesource, "wb") as outputfile:
                        outputfile.write(new_encode_cfg)
                except OSError as err:
                    log(ExitCode.INTERNAL_ERROR, f"'{state.ARGS.filesource}' {err}", line=lineno())
            log_restore_result(f"{dryrun}Restore successful to file '{state.ARGS.filesource}' from '{restorefilename}'")

    new_encode_cfg, jsonconfig = load_restorefile()
    if new_encode_cfg is None:
        return

    new_decode_cfg = decrypt_encrypt(new_encode_cfg, has_header=(len(new_encode_cfg) > config['info']['template_size']))
    # add tar header if config contains appended settings
    if (len(new_encode_cfg) > config['info']['template_size']):
        fsize = len(new_encode_cfg)
        header = bytearray(TASM_FILE_SETTINGS.encode() + bytearray(16 - len(TASM_FILE_SETTINGS)))
        struct.pack_into("<H", header, 14, fsize + 16)
        new_encode_cfg = header + new_encode_cfg

    check_restore_compatibility(new_decode_cfg, jsonconfig)

    if state.ARGS.verbose:
        # get binary header and template to use
        log(msg=f"Config file contains data of Tasmota v{get_versionstr(config['info']['version'])}", type_=LogType.INFO)
    if state.ARGS.forcerestore or new_encode_cfg != config['encode']:
        write_restore(new_encode_cfg)
    else:
        state.EXIT_CODE = ExitCode.RESTORE_SKIPPED
        log_restore_result("Restore skipped, configuration data unchanged")
