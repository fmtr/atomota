"""Conversion between binary configuration and value mappings."""

import platform
import struct
import time
from datetime import datetime, timezone

from decode_config import state
from decode_config.codec import config_has_settings_header, get_settingcrc, get_settingcrc32, get_versionstr
from decode_config.constants import VIRTUAL, VERSION
from decode_config.errors import ConfigError, ExitCode
from decode_config.fields import get_field, is_filtergroup, set_cmnd, set_field
from decode_config.hardware import HARDWARE, Esp
from decode_config.logs import LogType, log
from decode_config.models import Config, FieldAddress, FieldCommand, FieldData, FieldDef, Header, HeaderData, HeaderEnvironment, HeaderTemplate, Version
from decode_config.settingfiles import mapping2setting, setting2mapping


def bin2mapping(config: Config, raw: bool = False) -> dict[str, object]:
    """

    Value mapping of decoded configuration data, raw values only when `raw` is set.

    """

    cfg_size = read_size(config)
    cfg_crc = read_crc(config)
    cfg_crc32 = read_crc32(config)
    cfg_timestamp = read_timestamp(config)
    report_checksums(config, cfg_crc, cfg_crc32)

    root = FieldDef(
        hardware=Esp.ESP,
        format=config['info'].template,
        address=FieldAddress(base=0),
        data=FieldData(command=FieldCommand(group=VIRTUAL)),
    )
    if raw:
        valuemapping = get_field(config['decode'], config['info'].hardware, None, root, ignoregroup=True, converter=False)
    else:
        valuemapping = get_field(config['decode'], config['info'].hardware, None, root, ignoregroup=False)
        drop_empty_values(valuemapping)

    if config_has_settings_header(config['encode']) and (raw or is_filtergroup("Settings")):
        cfg = config['decode'][config['info'].template_size:]
        valuemapping['settings'] = setting2mapping(cfg, config)

    valuemapping['header'] = build_header(config, cfg_crc, cfg_crc32, cfg_size, cfg_timestamp).model_dump(exclude_none=True)
    return valuemapping


def read_size(config: Config) -> int | None:
    """

    Settings size recorded in the image, None when the template has no such field.

    """

    fielddef = config['info'].template.get('cfg_size')
    if fielddef is None:
        return None

    size = get_field(config['decode'], Esp.ESP, 'cfg_size', fielddef, raw=True, ignoregroup=True)
    template_size = config['info'].template_size
    if size > template_size:
        log(msg=f"Number of bytes read does not match - read {size}, expected {template_size} byte", type_=LogType.WARNING)
    if size < template_size:
        raise ConfigError(ExitCode.DATA_SIZE_MISMATCH, f"Number of bytes read to small to process - read {size}, expected {template_size} byte")

    return size


def read_crc(config: Config) -> int:
    """

    Settings checksum read from the image, calculated when the template has no such field.

    """

    fielddef = config['info'].template.get('cfg_crc')
    if fielddef is not None:
        return get_field(config['decode'], Esp.ESP, 'cfg_crc', fielddef, raw=True, ignoregroup=True)

    return get_settingcrc(config['decode'][:config['info'].template_size])


def read_crc32(config: Config) -> int:
    """

    Settings CRC32 read from the image, calculated when the template has no such field.

    """

    fielddef = config['info'].template.get('cfg_crc32')
    if fielddef is not None:
        return get_field(config['decode'], Esp.ESP, 'cfg_crc32', fielddef, raw=True, ignoregroup=True)

    return get_settingcrc32(config['decode'][:config['info'].template_size])


def read_timestamp(config: Config) -> int:
    """

    Timestamp of the image, the current time when the template has no such field.

    """

    fielddef = config['info'].template.get('cfg_timestamp')
    if fielddef is not None:
        return get_field(config['decode'], Esp.ESP, 'cfg_timestamp', fielddef, raw=True, ignoregroup=True)

    return int(time.time())


def report_checksums(config: Config, crc: int, crc32: int) -> None:
    """

    Warn when a checksum stored in the image does not match the data read.

    """

    settings = config['decode'][:config['info'].template_size]
    if config['info'].template.get('cfg_crc32') is not None:
        if crc32 != get_settingcrc32(settings):
            log(msg=f"Data CRC32 error, read 0x{crc32:8x} should be 0x{get_settingcrc32(settings):8x}", type_=LogType.WARNING)
        return

    if config['info'].template.get('cfg_crc') is not None:
        if crc != get_settingcrc(settings):
            log(msg=f"Data CRC error, read 0x{crc:4x} should be 0x{get_settingcrc(settings):4x}", type_=LogType.WARNING)


def drop_empty_values(valuemapping: dict[str, object]) -> None:
    """

    Remove the mapping keys holding an empty sequence.

    """

    for key, value in list(valuemapping.items()):
        if isinstance(value, (dict, list, tuple)) and not value:
            valuemapping.pop(key)


def build_header(config: Config, crc: int, crc32: int, size: int | None, timestamp: int) -> Header:
    """

    Header describing the decoded configuration image.

    """

    data = HeaderData(
        crc=hex(get_settingcrc(config['decode'][:config['info'].template_size])),
        size=len(config['decode']),
    )
    template = HeaderTemplate(
        version=Version(name=get_versionstr(config['info'].template_version), id=hex(config['info'].template_version)),
        crc=hex(crc),
    )
    env = HeaderEnvironment(
        platform=platform.platform(),
        system=f'{platform.system()} {platform.machine()} {platform.release()} {platform.version()}',
        python=platform.python_version(),
        script=f"decode-config v{VERSION}",
    )
    if state.OPTIONS.debug:
        env.param = {key: value for key, value in state.OPTIONS.model_dump().items() if key != "password"}

    if config['info'].template.get('cfg_crc') is not None and size is not None:
        template.size = size
    if config['info'].template.get('cfg_crc32') is not None:
        template.crc32 = hex(crc32)
        data.crc32 = hex(get_settingcrc32(config['decode'][:config['info'].template_size]))
    if config['info'].version:
        data.version = Version(name=get_versionstr(config['info'].version), id=hex(config['info'].version))

    cfg_hardware_def = config['info'].template.get('config_version')
    if cfg_hardware_def is not None:
        cfg_hardware = get_field(config['decode'], Esp.ESP, 'config_version', cfg_hardware_def, raw=True, ignoregroup=True)
        data.hardware = HARDWARE.str(cfg_hardware)

    timestamp_text = datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    return Header(timestamp=timestamp_text, data=data, template=template, env=env)


def mapping2bin(config: Config, jsonconfig: dict[str, object], filename: str = "") -> bytearray:
    """

    Decoded configuration data with the restored values written into it.

    """

    buffer = bytearray(config['decode'])

    for name, data in jsonconfig.items():
        if name == 'settings':
            buffer = mapping2setting(buffer, data, config)
            continue
        write_setting(config, buffer, name, data, filename)

    write_checksum(config, buffer)
    return buffer


def write_setting(config: Config, buffer: bytearray, name: str, data: object, filename: str) -> None:
    """

    Write one restored value into the settings buffer.

    """

    fielddef = config['info'].template.get(name)
    if fielddef is None:
        if name != 'header':
            log(msg=f"Restore file '{filename}' contains obsolete name '{name}', skipped", type_=LogType.WARNING)
        return

    # several keys may map to the same bytes (e.g. keeloq_* and marbella_*/wizmote_comm_id, which are a
    # union in Tasmota), an unchanged key must not overwrite the change of another key
    if is_unchanged(config, name, fielddef, data):
        return

    set_field(buffer, config['info'].hardware, name, fielddef, data, addroffset=0, filename=filename)


def is_unchanged(config: Config, name: str, fielddef: FieldDef, data: object) -> bool:
    """

    Whether a restored value already matches the value in the settings data.

    """

    try:
        return get_field(config['decode'], config['info'].hardware, name, fielddef) == data
    except (KeyError, IndexError, TypeError, ValueError, struct.error):
        return False


def write_checksum(config: Config, buffer: bytearray) -> None:
    """

    Store the checksum of the settings data in the buffer, CRC32 taking precedence over CRC.

    """

    settings = buffer[:config['info'].template_size]
    crc32_fielddef = config['info'].template.get('cfg_crc32')
    if crc32_fielddef is not None:
        struct.pack_into(crc32_fielddef.format, buffer, crc32_fielddef.address.base, get_settingcrc32(settings))
        return

    crc_fielddef = config['info'].template.get('cfg_crc')
    if crc_fielddef is not None:
        struct.pack_into(crc_fielddef.format, buffer, crc_fielddef.address.base, get_settingcrc(settings))


def mapping2cmnd(config: Config) -> dict[str, list[str]]:
    """

    Tasmota commands restoring the grouped configuration data.

    """

    cmnds = {}
    for name, mapping in config['groupmapping'].items():
        fielddef = config['info'].template.get(name)
        if fielddef is not None:
            cmnds = set_cmnd(cmnds, config['info'].hardware, name, fielddef, config['groupmapping'], mapping, addroffset=0)
        elif name not in ('header', 'settings'):
            log(msg=f"Restore file contains obsolete name '{name}', skipped", type_=LogType.WARNING)

    return {key: list(dict.fromkeys(commands)) for key, commands in cmnds.items()}
