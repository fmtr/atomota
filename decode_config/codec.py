"""Configuration image header, size and CRC handling."""

import struct

from decode_config.constants import CONFIG_FILE_XOR, STR_CODING, TASM_FILE_SETTINGS
from decode_config.errors import ConfigError, ExitCode
from decode_config.fields import get_field
from decode_config.hardware import HARDWARE, Esp
from decode_config.models import ConfigInfo, FieldDef
from decode_config.settings import SETTINGS
from decode_config.settings.legacy import SETTING_6_2_1

# the version field is read before the matching template is known
VERSION_FIELD = FieldDef.model_validate(SETTING_6_2_1['version'])


def get_templatesizes() -> list[int]:
    """

    Sizes of all supported settings templates, each once.

    """
    return list({template.size for template in SETTINGS})


def get_config_info(decode_cfg: bytes | bytearray) -> ConfigInfo:
    """

    Recognise version, platform and settings template of decrypted configuration data.

    """
    version = get_field(decode_cfg, Esp.ESP, 'version', VERSION_FIELD, raw=True, ignoregroup=True)

    # identify hardware (config_version) and the template matching the config version
    config_version = HARDWARE.config_versions.index(Esp.ESP82)  # default legacy
    for template in sorted(SETTINGS, key=lambda template: template.version, reverse=True):
        if version < template.version:
            continue

        fielddef = template.fields.get('config_version')
        if fielddef is not None:
            config_version = get_field(decode_cfg, Esp.ESP, 'config_version', fielddef, raw=True, ignoregroup=True)
            if config_version >= len(HARDWARE.config_versions):
                raise ConfigError(ExitCode.INVALID_DATA, f"Invalid data in config (config_version is {config_version}, valid range [0,{len(HARDWARE.config_versions) - 1}])")

        info = ConfigInfo(
            hardware=config_version,
            version=version,
            template_version=template.version,
            template_size=template.size,
            template=template.fields,
            textpools=template.textpools,
        )
        return info

    raise ConfigError(ExitCode.UNSUPPORTED_VERSION, f"Tasmota configuration version v{get_versionstr(version)} not supported")


def get_versionstr(version: int) -> str:
    """

    Human readable Tasmota version of a stored version number.

    """
    major = (version >> 24) & 0xff
    minor = (version >> 16) & 0xff
    release = (version >> 8) & 0xff
    subrelease = version & 0xff

    if not subrelease:
        subreleasestr = ""
    elif major >= 6:
        subreleasestr = str(subrelease)
    else:
        subreleasestr = chr(subrelease + ord('a') - 1)

    separator = "." if major >= 6 and subreleasestr else ""
    return f"{major:d}.{minor:d}.{release:d}{separator}{subreleasestr}"


def decrypt_encrypt(obj: bytes | bytearray, has_header: bool = False) -> bytearray:
    """

    Apply the Tasmota XOR scrambling, which is its own inverse.

    """
    dobj = bytearray(obj[0:2])
    offset = 16 if has_header else 0
    for i in range(2, len(obj)):
        dobj.append((obj[i] ^ (CONFIG_FILE_XOR + i + offset)) & 0xff)

    return dobj


def get_settingcrc(dobj: bytes | bytearray) -> int:
    """

    Checksum of the settings data of a configuration image, skipping the stored checksum.

    """
    crc = 0
    config_info = get_config_info(dobj)
    for i in range(0, config_info.template_size):
        if i not in (14, 15):
            crc += dobj[i] * (i + 1)

    return crc & 0xffff


def get_settingcrc32(dobj: bytes | bytearray) -> int:
    """

    CRC32 of the settings data of a configuration image, skipping the stored checksum.

    """
    return get_cfgcrc32(dobj[:-4])


def get_cfgcrc32(data: bytes | bytearray) -> int:
    """

    Tasmota GetCfgCrc32() of binary data, used for the settings files.

    """
    crc = 0
    for byte_ in data:
        crc ^= byte_
        for _ in range(0, 8):
            crc = (crc >> 1) ^ (-int(crc & 1) & 0xEDB88320)

    return ~crc & 0xffffffff


def config_has_settings_header(obj: bytes | bytearray) -> bool:
    """

    Whether the configuration data carries the header of appended settings files.

    """
    return obj[0:len(TASM_FILE_SETTINGS)] == TASM_FILE_SETTINGS.encode(STR_CODING)


def config_settings_size(encode_cfg: bytes | bytearray) -> int:
    """

    Size of the settings data announced by the header of the configuration data.

    """
    return struct.unpack_from('<H', encode_cfg[0:16], 14)[0] - 16
