"""Configuration image header, size and CRC handling."""

import struct
from decode_config.constants import CONFIG_FILE_XOR, STR_CODING, TASM_FILE_SETTINGS
from decode_config.errors import ExitCode
from decode_config.fields import get_field
from decode_config.hardware import HARDWARE, Esp
from decode_config.logs import lineno, log
from decode_config.models import ConfigInfo, FieldDef
from decode_config.settings import SETTINGS
from decode_config.settings.legacy import SETTING_6_2_1

# the version field is read before the matching template is known
VERSION_FIELD = FieldDef.model_validate(SETTING_6_2_1['version'])
def get_templatesizes():
    """
    Get all possible template sizes as list

    @return:
        template sizes as list []
    """
    sizes = []
    for cfg in SETTINGS:
        sizes.append(cfg.size)
    # return unique sizes only (remove duplicates)
    return list(set(sizes))

def get_config_info(decode_cfg):
    """
    Extract info about loaded config

    @param decode_cfg:
        binary config data (decrypted)

    @return: dict
        hardware         int  config data hardware
        version          int  config data version
        template_version int  template version number
        template_size    int  config data size
        template         dict template dict (from SETTINGS)
    """
    version = 0x0
    size = template = textpools = None
    version = get_field(decode_cfg, Esp.ESP, 'version', VERSION_FIELD, raw=True, ignoregroup=True)
    template_version = version

    # identify hardware (config_version) and the template matching the config version
    config_version = HARDWARE.config_versions.index(Esp.ESP82)  # default legacy
    for cfg in sorted(SETTINGS, key=lambda s: s.version, reverse=True):
        if version < cfg.version:
            continue
        fielddef = cfg.fields.get('config_version', None)
        if fielddef is not None:
            config_version = get_field(decode_cfg, Esp.ESP, 'config_version', fielddef, raw=True, ignoregroup=True)
            if config_version >= len(HARDWARE.config_versions):
                log(ExitCode.INVALID_DATA, f"Invalid data in config (config_version is {config_version}, valid range [0,{len(HARDWARE.config_versions) - 1}])", line=lineno())
                config_version = HARDWARE.config_versions.index(Esp.ESP82)
        template_version = cfg.version
        size = cfg.size
        template = cfg.fields
        textpools = cfg.textpools
        break

    if template is None:
        log(ExitCode.UNSUPPORTED_VERSION, f"Tasmota configuration version v{get_versionstr(version)} not supported", line=lineno())

    return ConfigInfo(
        hardware=config_version,
        version=version,
        template_version=template_version,
        template_size=size,
        template=template,
        textpools=textpools,
        )

def get_versionstr(version):
    """
    Create human readable version string

    @param version:
        version integer

    @return:
        version string
    """
    if isinstance(version, str):
        version = int(version, 0)
    major = ((version>>24) & 0xff)
    minor = ((version>>16) & 0xff)
    release = ((version>> 8) & 0xff)
    subrelease = (version & 0xff)
    if major >= 6:
        if subrelease > 0:
            subreleasestr = str(subrelease)
        else:
            subreleasestr = ''
    else:
        if subrelease > 0:
            subreleasestr = str(chr(subrelease+ord('a')-1))
        else:
            subreleasestr = ''
    return f"{major:d}.{minor:d}.{release:d}{'.' if major >= 6 and subreleasestr != '' else ''}{subreleasestr}"

def decrypt_encrypt(obj, has_header=False):
    """
    Decrpt/Encrypt binary config data

    @param obj:
        binary config data
    @param has_header:
        True if config data contains a tar header

    @return:
        decrypted configuration (if obj contains encrypted data)
    """
    dobj = bytearray(obj[0:2])
    offset = 16 if has_header else 0
    for i in range(2, len(obj)):
        dobj.append((obj[i] ^ (CONFIG_FILE_XOR + i + offset)) & 0xff)
    return dobj

def get_settingcrc(dobj):
    """
    Return binary config data calclulated crc

    @param dobj:
        decrypted binary config data

    @return:
        2 byte unsigned integer crc value
    """
    crc = 0
    config_info = get_config_info(dobj)
    for i in range(0, config_info.template_size):
        if i not in [14, 15]: # Skip crc
            byte_ = dobj[i]
            crc += byte_ * (i+1)

    return crc & 0xffff

def get_settingcrc32(dobj):
    """
    Return binary config data calclulated crc32

    @param dobj:
        decrypted binary config data

    @return:
        4 byte unsigned integer crc value
    """
    crc = 0
    for i in range(0, len(dobj)-4):
        crc ^= dobj[i]
        for _ in range(0, 8):
            crc = (crc >> 1) ^ (-int(crc & 1) & 0xEDB88320)

    return ~crc & 0xffffffff

def config_has_settings_header(obj):
    """
    Check if config contains additonal setting file header

    @param obj: binary
        binary config data

    @return:
        true if config contains appended setting files
    """
    try:
        return obj[0:len(TASM_FILE_SETTINGS)].decode(STR_CODING) == TASM_FILE_SETTINGS
    except (ValueError, AttributeError, TypeError):
        return False

def config_settings_size(config):
    """
    Returns whole settings size (without unscrambled tar header)

    @param config: dict

    @return:
        settings size
    """
    return struct.unpack_from('<H', config['encode'][0:16], 14)[0] - 16

def get_cfgcrc32(data):
    """
    Return Tasmota GetCfgCrc32() of binary data (used for the setting files)

    @param data: bytes-like
    @return: 4 byte unsigned integer crc value
    """
    crc = 0
    for byte_ in data:
        crc ^= byte_
        for _ in range(0, 8):
            crc = (crc >> 1) ^ (-int(crc & 1) & 0xEDB88320)

    return ~crc & 0xffffffff
