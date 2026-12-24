"""Tasmota setting, driver and script side-car files."""

import base64
import json
import os.path
import struct

from decode_config import state
from decode_config.codec import get_cfgcrc32
from decode_config.constants import STR_CODING, TASM_FILE_JSON_DRIVER
from decode_config.errors import ConfigError, ExitCode
from decode_config.fielddef import get_fieldlength
from decode_config.fields import get_field, set_field
from decode_config.hardware import HARDWARE
from decode_config.logs import LogType, log
from decode_config.models import Config, FieldDef


def load_tasmotaconfig(filename: str) -> bytes:
    """

    Raw, still encoded content of a Tasmota configuration file.

    """

    if not os.path.isfile(filename):
        raise ConfigError(ExitCode.FILE_NOT_FOUND, f"File '{filename}' not found")

    if state.OPTIONS.verbose:
        log(msg=f"Load data from file '{filename}'", type_=LogType.INFO)

    with open(filename, "rb") as tasmotafile:
        return tasmotafile.read()


def settingfile_fielddef(config: Config, filename: str) -> tuple[dict[str, FieldDef] | None, int]:
    """

    Member definitions and size of a setting file, (None, 0) when the used template does not define it.

    """

    fielddef = config['info'].template.get(filename)
    if fielddef is None or not isinstance(fielddef.format, dict):
        return None, 0

    if not HARDWARE.match(fielddef.hardware, config['info'].hardware):
        return None, 0

    members = fielddef.format
    size = max((member.address.base + get_fieldlength(member) for member in members.values()), default=0)
    return members, size


def settingfile_decode(config: Config, members: dict[str, FieldDef], raw: bytes | bytearray) -> dict[str, object]:
    """

    Values of a binary setting file, read with its member definitions.

    """

    values = {}
    for name, member in members.items():
        value = get_field(raw, config['info'].hardware, name, member, ignoregroup=True)
        if value is not None:
            values[name] = value

    return values


def drvfile2json(config: Config, filename: str, raw: bytes | bytearray) -> dict[str, object] | str:
    """

    Decoded content of a setting file, or its base64 text when the template cannot decode it.

    """

    try:
        if TASM_FILE_JSON_DRIVER == filename:
            obj = json.loads(bytes(raw).decode(STR_CODING))
            if isinstance(obj, dict):
                return obj
        else:
            members, size = settingfile_fielddef(config, filename)
            # up to 3 bytes of alignment padding are accepted
            if members is not None and size <= len(raw) <= size + 3:
                return settingfile_decode(config, members, raw)
    except (ValueError, TypeError, struct.error, IndexError):
        pass

    return base64.b64encode(raw).decode(STR_CODING)


def json2drvfile(config: Config, filename: str, data: dict[str, object], base: bytes | bytearray | None) -> bytearray:
    """

    Binary data of a setting file holding the given values, with its crc32 set.

    """

    if TASM_FILE_JSON_DRIVER == filename:
        return json_driverfile(data, base)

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
        return bytearray(base)

    struct.pack_into('<L', new, 0, get_cfgcrc32(new[4:]))
    return new


def json_driverfile(data: dict[str, object], base: bytes | bytearray | None) -> bytearray:
    """

    JSON text of the driver settings file, kept unchanged when the values already match.

    """

    try:
        if base is not None and json.loads(bytes(base).decode(STR_CODING)) == data:
            return bytearray(base)
    except ValueError:
        pass

    return bytearray(json.dumps(data, separators=(',', ':')).encode(STR_CODING))


def setting2files(obj: bytes | bytearray) -> dict[str, bytearray]:
    """

    Setting files of the appended files block, by filename.

    """

    files = {}
    offset = 0

    while True:
        try:
            raw_name = struct.unpack_from('14s', obj, offset)[0]
            size = struct.unpack_from('<H', obj, offset + 14)[0]
            name = raw_name[: raw_name.find(0)].decode(STR_CODING)
        except (struct.error, UnicodeDecodeError):
            return files

        if not name or size == 0:
            return files

        files[name] = bytearray(obj[offset + 16:offset + 16 + size])
        offset += ((size + 16) // 16) * 16 + 16


def setting2mapping(obj: bytes | bytearray, config: Config) -> dict[str, object]:
    """

    Setting files of the appended files block decoded to readable keys, unknown files base64 encoded.

    """

    return {name: drvfile2json(config, name, raw) for name, raw in setting2files(obj).items()}


def mapping2setting(obj: bytearray, new_files: dict[str, object], config: Config) -> bytearray:
    """

    Decoded configuration data with the restored setting files merged into its appended files block.

    """

    template_size = config['info'].template_size
    new_decode = obj[:template_size]
    new_settings = obj[template_size:]

    if len(new_decode) == len(obj) or not new_files:
        return new_decode + new_settings

    files = setting2files(new_settings)
    for filename, data in new_files.items():
        cfg = restored_file(config, filename, data, files.get(filename))
        if cfg is None:
            continue
        report_file_change(filename, cfg, files)
        files[filename] = cfg

    return new_decode + files2setting(files)


def restored_file(config: Config, filename: str, data: object, base: bytearray | None) -> bytearray | None:
    """

    Binary data of one restored setting file, None when the JSON value cannot be read.

    """

    if isinstance(data, dict):
        try:
            return json2drvfile(config, filename, data, base)
        except (ValueError, TypeError, KeyError, struct.error) as err:
            log(msg=f"JSON value for the settings file '{filename}' is invalid ({err}), skipped", type_=LogType.WARNING)
            return None

    if not isinstance(data, str):
        log(msg=f"JSON value for the settings file '{filename}' is invalid (must be object, base64 or hex)", type_=LogType.WARNING)
        return None

    try:
        return bytearray(bytes.fromhex(data))
    except ValueError:
        pass

    try:
        return bytearray(base64.decodebytes(data.encode(STR_CODING)))
    except ValueError:
        log(msg=f"JSON value for the settings file '{filename}' is invalid (must be base64 or hex)", type_=LogType.WARNING)
        return None


def report_file_change(filename: str, cfg: bytearray, files: dict[str, bytearray]) -> None:
    """

    Report a changed or added setting file when reporting every step.

    """

    if not state.OPTIONS.verbose:
        return

    if filename not in files:
        log(msg=f"Setting file '{filename}' added", type_=LogType.INFO)
        return

    if cfg != files[filename]:
        log(msg=f"Setting file '{filename}' changed", type_=LogType.INFO)


def files2setting(files: dict[str, bytearray]) -> bytearray:
    """

    Appended files block holding the given setting files.

    """

    settings = bytearray()
    for filename, cfg in files.items():
        size = len(cfg)
        header = bytearray(filename.encode())
        header.extend(bytearray(16 - len(filename)))
        struct.pack_into("<H", header, 14, size)

        data = bytearray(cfg)
        data.extend(bytearray(((size // 16) * 16) + 16 - size))
        settings += header + data

    return settings
