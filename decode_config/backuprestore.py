"""Backup and restore of Tasmota configuration data."""

from __future__ import annotations

import json
import os.path
import struct

from decode_config import state
from decode_config.codec import config_has_settings_header, decrypt_encrypt, get_config_info, get_versionstr
from decode_config.constants import BINARYFILE_MAGIC, SIMULATING, STR_CODING, TASM_FILE_SETTINGS
from decode_config.errors import ConfigError, ExitCode
from decode_config.formats import FileType, get_filetype, get_jsonstr, make_filename
from decode_config.hardware import HARDWARE, Esp
from decode_config.logs import LogType, log
from decode_config.mapping import mapping2bin
from decode_config.options import SourceKind
from decode_config.transports.http import push_http
from decode_config.transports.mqtt import push_mqtt


def backup_dmp(backup_filename: str, config: dict[str, object]) -> None:
    """Write the encrypted configuration data in Tasmota dmp format."""

    with open(backup_filename, "wb") as backupfp:
        backupfp.write(config["encode"])


def backup_bin(backup_filename: str, config: dict[str, object]) -> None:
    """Write the decrypted configuration data as a binary file with a settings header."""

    with open(backup_filename, "wb") as backupfp:
        if config["header"] is not None:
            # add the tar header for the config with the driver config files
            backupfp.write(settings_header(len(config["decode"]) + 16))
        backupfp.write(config["decode"])
        backupfp.write(struct.pack("<L", BINARYFILE_MAGIC))


def backup_json(backup_filename: str, config: dict[str, object]) -> None:
    """Write the grouped configuration mapping as a JSON file."""

    with open(backup_filename, "w", encoding=STR_CODING) as backupfp:
        backupfp.write(get_jsonstr(config["groupmapping"], state.OPTIONS.jsonsort, state.OPTIONS.jsonindent,
                                   state.OPTIONS.jsoncompact, state.OPTIONS.jsonheader))


BACKUP_WRITERS = {
    FileType.DMP.lower(): ("Tasmota", FileType.DMP, backup_dmp),
    FileType.BIN.lower(): ("binary", FileType.BIN, backup_bin),
    FileType.JSON.lower(): ("JSON", FileType.JSON, backup_json),
}
BACKUP_EXT = {f".{filetype.lower()}": filetype for filetype in (FileType.BIN, FileType.DMP, FileType.JSON)}


def settings_header(size: int) -> bytearray:
    """The Tasmota settings file tar header announcing `size` bytes of appended data."""

    header = bytearray(TASM_FILE_SETTINGS.encode() + bytearray(16 - len(TASM_FILE_SETTINGS)))
    struct.pack_into("<H", header, 14, size)

    return header


def backup(backupfile: str, backupfileformat: str, config: dict[str, object]) -> None:
    """Write the configuration data to a backup file."""

    # a possible extension in the filename overrules the given backup file format
    backupfileformat = BACKUP_EXT.get(os.path.splitext(backupfile)[1].lower(), backupfileformat).lower()
    if backupfileformat not in BACKUP_WRITERS:
        return

    fileformat, filetype, write = BACKUP_WRITERS[backupfileformat]
    backup_filename = make_filename(backupfile, filetype, config["valuemapping"])
    dryrun = SIMULATING if state.OPTIONS.dryrun else ""
    if state.OPTIONS.dryrun and state.OPTIONS.verbose:
        log(msg="Do not write backup files for dry run", type_=LogType.INFO)
    if state.OPTIONS.verbose:
        log(msg=f"{dryrun}Writing backup file '{backup_filename}' ({fileformat} format)", type_=LogType.INFO)

    if not state.OPTIONS.dryrun:
        try:
            write(backup_filename, config)
        except (OSError, ValueError, TypeError, struct.error) as err:
            raise ConfigError(ExitCode.INTERNAL_ERROR, f"'{backup_filename}' {err}") from err

    log(msg=f"{dryrun}Backup successful to '{backup_filename}' ({fileformat} format)", type_=LogType.INFO)


def restore(restorefile: str, backupfileformat: str, config: dict[str, object]) -> bool:
    """
    Restore the configuration data of a backup file to the source.

    False is returned when the source was left untouched because it already has the data.
    """

    restorefileformat = BACKUP_EXT.get(f".{backupfileformat.lower()}")
    restorefilename = make_filename(restorefile, restorefileformat, config["valuemapping"])
    filetype = get_filetype(restorefilename)

    def load_restorefile() -> tuple[bytes, dict | None]:
        """Read the restore file and convert it into encrypted binary Tasmota config data."""

        jsonconfig = None
        if filetype is FileType.DMP:
            if state.OPTIONS.verbose:
                log(msg=f"Reading restore file '{restorefilename}' (Tasmota format)", type_=LogType.INFO)
            try:
                with open(restorefilename, "rb") as restorefp:
                    new_encode_cfg = restorefp.read()
            except OSError as err:
                raise ConfigError(ExitCode.INTERNAL_ERROR, f"'{restorefilename}' {err}") from err
            if config_has_settings_header(new_encode_cfg):
                new_encode_cfg = new_encode_cfg[16:]

        elif filetype is FileType.BIN:
            if state.OPTIONS.verbose:
                log(msg=f"Reading restore file '{restorefilename}' (Binary format)", type_=LogType.INFO)
            try:
                with open(restorefilename, "rb") as restorefp:
                    restorebin = restorefp.read()
            except OSError as err:
                raise ConfigError(ExitCode.INTERNAL_ERROR, f"'{restorefilename}' {err}") from err
            if config_has_settings_header(restorebin):
                restorebin = restorebin[16:]
            magic_size = struct.calcsize("<L")
            if struct.unpack_from("<L", restorebin, 0)[0] == BINARYFILE_MAGIC:
                # remove the file format identifier of the outdated header at the beginning
                restorebin = restorebin[magic_size:]
            else:
                # remove the file format identifier appended at the end
                restorebin = restorebin[:-magic_size]
            new_encode_cfg = decrypt_encrypt(restorebin, has_header=(len(restorebin) > config["info"].template_size))

        elif filetype in (FileType.JSON, FileType.INVALID_JSON):
            if state.OPTIONS.verbose:
                log(msg=f"Reading restore file '{restorefilename}' (JSON format)", type_=LogType.INFO)
            try:
                with open(restorefilename, "r", encoding=STR_CODING) as restorefp:
                    jsonconfig = json.load(restorefp)
            except ValueError as err:
                raise ConfigError(ExitCode.JSON_READ_ERROR, f"File '{restorefilename}' invalid JSON: {err}") from err
            new_decode_cfg = mapping2bin(config, jsonconfig, restorefilename)
            new_encode_cfg = decrypt_encrypt(new_decode_cfg, has_header=(len(new_decode_cfg) > config["info"].template_size))

        elif filetype is FileType.FILE_NOT_FOUND:
            raise ConfigError(ExitCode.FILE_NOT_FOUND, f"File '{restorefilename}' not found")
        elif filetype is FileType.INCOMPLETE_JSON:
            raise ConfigError(ExitCode.JSON_READ_ERROR, f"File '{restorefilename}' incomplete JSON, missing name 'header'")
        elif filetype is FileType.INVALID_BIN:
            raise ConfigError(ExitCode.FILE_READ_ERROR, f"File '{restorefilename}' invalid BIN format")
        else:
            raise ConfigError(ExitCode.FILE_READ_ERROR, f"File '{restorefilename}' unknown error")

        return new_encode_cfg, jsonconfig

    def check_restore_compatibility(new_decode_cfg: bytes, jsonconfig: dict | None) -> None:
        """Stop when the restore data does not fit the hardware or version of the source."""

        kind = state.OPTIONS.source_kind
        restore_source_type = "File" if kind is SourceKind.FILE else "Device" if kind is SourceKind.HTTP else "Data"
        restore_source_name = state.OPTIONS.source

        if filetype in (FileType.DMP, FileType.BIN):
            new_config_info = get_config_info(new_decode_cfg)
            new_config_version = new_config_info.hardware
        else:
            try:
                new_config_version = jsonconfig["config_version"]
            except (KeyError, TypeError):
                new_config_version = HARDWARE.config_versions.index(Esp.ESP82)
        config_version = config["info"].hardware
        if config_version != new_config_version:
            raise ConfigError(
                ExitCode.RESTORE_DATA_ERROR,
                f"Restore data incompatibility: {restore_source_type} '{restore_source_name}' "
                f"hardware is '{HARDWARE.str(config_version)}', "
                f"restore file '{restorefilename}' is for hardware '{HARDWARE.str(new_config_version)}'",
            )

        if filetype in (FileType.DMP, FileType.BIN):
            version_new_data = new_config_info.version
            version_device = config["info"].version
            if version_device != version_new_data:
                raise ConfigError(
                    ExitCode.RESTORE_DATA_ERROR,
                    f"Restore binary data incompatibility: {restore_source_type} '{restore_source_name}' "
                    f"v'{get_versionstr(version_device)}', restore file '{restorefilename}' v'{get_versionstr(version_new_data)}'",
                )

    def write_restore(new_encode_cfg: bytes) -> None:
        """Write the restore data to the device or file of the source."""

        dryrun = SIMULATING if state.OPTIONS.dryrun else ""
        if state.OPTIONS.dryrun and state.OPTIONS.verbose:
            log(msg="Configuration data changed but leaving untouched, simulating writes for dry run", type_=LogType.INFO)

        if state.OPTIONS.source_kind is SourceKind.FILE:
            target = state.OPTIONS.source_path
            if state.OPTIONS.verbose:
                log(msg=f"{dryrun}Write new data to file '{target}' using restore file '{restorefilename}'", type_=LogType.INFO)
            if not state.OPTIONS.dryrun:
                try:
                    with open(target, "wb") as outputfile:
                        outputfile.write(new_encode_cfg)
                except OSError as err:
                    raise ConfigError(ExitCode.INTERNAL_ERROR, f"'{target}' {err}") from err
            log(msg=f"{dryrun}Restore successful to file '{target}' from '{restorefilename}'", type_=LogType.INFO)
            return

        target = state.OPTIONS.source
        push = push_http if state.OPTIONS.source_kind is SourceKind.HTTP else push_mqtt
        if state.OPTIONS.verbose:
            log(msg=f"{dryrun}Push new data to '{target}' using restore file '{restorefilename}'", type_=LogType.INFO)
        if not state.OPTIONS.dryrun:
            push(new_encode_cfg)
        log(msg=f"{dryrun}Restore successful to device '{target}' from '{restorefilename}'", type_=LogType.INFO)

    new_encode_cfg, jsonconfig = load_restorefile()

    new_decode_cfg = decrypt_encrypt(new_encode_cfg, has_header=(len(new_encode_cfg) > config["info"].template_size))
    if len(new_encode_cfg) > config["info"].template_size:
        # add the tar header if the config contains appended settings
        new_encode_cfg = settings_header(len(new_encode_cfg) + 16) + new_encode_cfg

    check_restore_compatibility(new_decode_cfg, jsonconfig)

    if state.OPTIONS.verbose:
        log(msg=f"Config file contains data of Tasmota v{get_versionstr(config['info'].version)}", type_=LogType.INFO)
    if not (state.OPTIONS.forcerestore or new_encode_cfg != config["encode"]):
        log(msg="Restore skipped, configuration data unchanged", type_=LogType.INFO)
        return False

    write_restore(new_encode_cfg)

    return True
