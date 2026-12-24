"""Tasmota setting, driver and script side-car files."""

import base64
import json
import os.path
import struct
from decode_config.codec import get_cfgcrc32
from decode_config.constants import STR_CODING, TASM_FILE_JSON_DRIVER
from decode_config.errors import ExitCode
from decode_config.fielddef import get_fieldlength
from decode_config.fields import get_field, set_field
from decode_config.hardware import HARDWARE
from decode_config.logs import LogType, lineno, log
from decode_config import state
def load_tasmotaconfig(filename):
    """
    Load config from Tasmota file

    @param filename:
        filename to load

    @return:
        binary config data (encrypted) or None on error
    """
    encode_cfg = None

    # read config from a file
    if not os.path.isfile(filename):    # check file exists
        log(ExitCode.FILE_NOT_FOUND, f"File '{filename}' not found", line=lineno())

    if state.ARGS.verbose or ((state.ARGS.backupfile is not None or state.ARGS.restorefile is not None) and not state.ARGS.output):
        log(msg=f"Load data from file '{state.ARGS.filesource}'", type_=LogType.INFO if state.ARGS.verbose else None)
    try:
        with open(filename, "rb") as tasmotafile:
            encode_cfg = tasmotafile.read()
    except OSError as err:
        log(ExitCode.INTERNAL_ERROR, f"'{filename}' {err}", line=lineno())

    return encode_cfg

def settingfile_fielddef(config, filename):
    """
    Members definition of a setting file and its size, (None, 0) when the file is not defined for the used config
    """
    fielddef = config['info'].template.get(filename)
    if fielddef is None or not isinstance(fielddef.format, dict):
        return None, 0
    if not HARDWARE.match(fielddef.hardware, config['info'].hardware):
        return None, 0
    size = max((member.address.base + get_fieldlength(member) for member in fielddef.format.values()), default=0)
    return fielddef.format, size

def settingfile_decode(config, members, raw):
    """
    Decode binary setting file data using the members definition
    """
    result = {}
    for name, member in members.items():
        value = get_field(raw, config['info'].hardware, name, member, ignoregroup=True)
        if value is not None:
            result[name] = value
    return result

def drvfile2json(config, filename, raw):
    """
    Decode a setting file to JSON compatible data

    @return:
        decoded data (dict) or the base64 encoded raw data if the file can not be decoded
    """
    try:
        if TASM_FILE_JSON_DRIVER == filename:
            obj = json.loads(bytes(raw).decode(STR_CODING))
            if isinstance(obj, dict):
                return obj
        else:
            members, size = settingfile_fielddef(config, filename)
            if members is not None and size <= len(raw) <= size + 3:      # up to 3 bytes alignment padding
                return settingfile_decode(config, members, raw)
    except (ValueError, TypeError, struct.error, IndexError):
        pass
    return base64.b64encode(raw).decode(STR_CODING)

def json2drvfile(config, filename, data, base):
    """
    Encode JSON data into a setting file

    @param base: existing binary file data or None
    @return:
        binary file data (with new crc32)
    """
    if TASM_FILE_JSON_DRIVER == filename:
        try:
            if base is not None and json.loads(bytes(base).decode(STR_CODING)) == data:
                return bytearray(base)      # nothing changed: keep file as is
        except ValueError:
            pass
        return bytearray(json.dumps(data, separators=(',', ':')).encode(STR_CODING))
    members, size = settingfile_fielddef(config, filename)
    if members is None:
        raise ValueError("file structure unknown for this Tasmota version")
    if base is None or not size <= len(base) <= size + 3:
        base = bytearray((size + 3) // 4 * 4)
    new = bytearray(base)
    current = settingfile_decode(config, members, base)
    for name, member in members.items():
        if name in data and data[name] != current.get(name):
            set_field(new, config['info'].hardware, name, member, data[name], filename=filename)
    if new[4:] == base[4:]:
        return bytearray(base)      # nothing changed: keep file as is (incl. crc32)
    struct.pack_into('<L', new, 0, get_cfgcrc32(new[4:]))
    return new

def setting2files(obj):
    """
    Splits binary setting files data into a dict of the single files

    @param obj:
        binary decoded setting file data

    @return:
        dict of filename: binary file data
    """
    files = {}
    offset = 0
    while True:
        try:
            name_ = struct.unpack_from('14s', obj, offset)[0][:struct.unpack_from('14s', obj, offset)[0].find(0)].decode(STR_CODING)
            if "" == name_:
                break
            length_ = struct.unpack_from('<H', obj[offset:], 14)[0]
            if 0 == length_:
                break
            files[name_] = bytearray(obj[offset + 16:offset + 16 + length_])
            offset += (int((length_ + 16) / 16) * 16) + 16
        except (struct.error, ValueError, TypeError):
            break

    return files

def setting2mapping(obj, config):
    """
    Decodes binary setting files data to mappings dict

    Known driver files are decoded to readable keys (see '/.drvsetNNN' definitions in SETTING_x), all other files are base64 encoded.

    @param obj:
        binary decoded setting file data

    @param config: dict
        config data (see bin2mapping())

    @return:
        mapped data as dictionary
    """
    return {name_: drvfile2json(config, name_, raw) for name_, raw in setting2files(obj).items()}

def mapping2setting(obj, new_files, config):
    """
    Merge setting files data from mapping dict into decoded binary

    @param obj:
        binary decoded config data

    @param new_files:
        new setting files dict

    @param config: dict
        config data (see bin2mapping())

    @return:
        merged binary decoded config data
    """

    template_size = config['info'].template_size
    # extract legacy config data w/o appened files
    try:
        new_decode = obj[:template_size]
    except TypeError:
        new_decode = bytearray()
    # extract appened files settings
    try:
        new_settings = obj[template_size:]
    except TypeError:
        new_settings = bytearray()
    if len(new_decode) < len(obj) and len(new_files) > 0:
        # config data has any setting files appended
        # extract settings files as dict
        files_ = setting2files(new_settings)
        for filename in new_files:
            data_ = new_files[filename]
            if isinstance(data_, dict):
                # decoded driver file
                try:
                    cfg = json2drvfile(config, filename, data_, files_.get(filename, None))
                except (ValueError, TypeError, KeyError, struct.error) as err:
                    log(ExitCode.DATA_SIZE_MISMATCH, f"JSON value for the settings file '{filename}' is invalid ({err}), skipped", type_=LogType.WARNING, line=lineno())
                    continue
            elif isinstance(data_, str):
                try:
                    # backward compatibility: try hex string decoding
                    cfg = bytearray(bytes.fromhex(data_))
                except (ValueError, TypeError):
                    # try base64 string decoding
                    try:
                        cfg = bytearray(base64.decodebytes(data_.encode(STR_CODING)))
                    except (ValueError, AttributeError, TypeError):
                        log(ExitCode.DATA_SIZE_MISMATCH, f"JSON value for the settings file '{filename}' is invalid (must be base64 or hex)", type_=LogType.WARNING, line=lineno())
                        continue
            else:
                log(ExitCode.DATA_SIZE_MISMATCH, f"JSON value for the settings file '{filename}' is invalid (must be object, base64 or hex)", type_=LogType.WARNING, line=lineno())
                continue
            if state.ARGS.verbose:
                if filename in files_:
                    if cfg != files_[filename]:
                        log(msg=f"Setting file '{filename}' changed", type_=LogType.INFO)
                else:
                    log(msg=f"Setting file '{filename}' added", type_=LogType.INFO)
            files_[filename] = cfg
        new_settings = bytearray()
        for filename, cfg in files_.items():
            fsize = len(cfg)
            header = bytearray(filename.encode())
            header.extend(bytearray(16 - len(filename)))
            struct.pack_into("<H", header, 14, fsize)
            cfg = bytearray(cfg)
            cfg.extend(bytearray(((int(fsize / 16) * 16) + 16) - fsize))
            new_settings += header + cfg

    return new_decode + new_settings
