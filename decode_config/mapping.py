"""Conversion between binary configuration and value mappings."""

from datetime import datetime, timezone
import os.path
import platform
import struct
import time
from decode_config.codec import config_has_settings_header, get_settingcrc, get_settingcrc32, get_versionstr
from decode_config.constants import METADATA, VIRTUAL
from decode_config.errors import ExitCode
from decode_config.fields import get_field, is_filtergroup, set_cmnd, set_field
from decode_config.hardware import HARDWARE
from decode_config.logs import LogType, lineno, log
from decode_config.settingfiles import mapping2setting, setting2mapping
from decode_config import state
def bin2mapping(config, raw=False):
    """
    Decodes binary data stream into pyhton mappings dict

    @param config: dict
        'encode': encoded config data
        "decode": decoded config data
        'info': dict about config data (see get_config_info())
    @param raw: boolean
        True: get full mapped data without conversion and without group filtering
        False: get mapped data with conversion enabled and group filtering

    @return:
        mapped data as dictionary
    """
    # check size if exists
    cfg_size = None
    cfg_size_fielddef = config['info']['template'].get('cfg_size', None)
    if cfg_size_fielddef is not None:
        cfg_size = get_field(config['decode'], HARDWARE.ESP, 'cfg_size', cfg_size_fielddef, raw=True, ignoregroup=True)
        # read size should be same as definied in setting
        if cfg_size > config['info']['template_size']:
            # may be processed
            log(ExitCode.DATA_SIZE_MISMATCH, f"Number of bytes read does not match - read {cfg_size}, expected {config['info']['template_size']} byte", type_=LogType.WARNING, line=lineno())
        elif cfg_size < config['info']['template_size']:
            # less number of bytes can not be processed
            log(ExitCode.DATA_SIZE_MISMATCH, f"Number of bytes read to small to process - read {cfg_size}, expected {config['info']['template_size']} byte", line=lineno())

    # get/calc crc
    cfg_crc_fielddef = config['info']['template'].get('cfg_crc', None)
    if cfg_crc_fielddef is not None:
        cfg_crc = get_field(config['decode'], HARDWARE.ESP, 'cfg_crc', cfg_crc_fielddef, raw=True, ignoregroup=True)
    else:
        cfg_crc = get_settingcrc(config['decode'][:config['info']['template_size']])

    # get/calc crc32
    cfg_crc32_fielddef = config['info']['template'].get('cfg_crc32', None)
    if cfg_crc32_fielddef is not None:
        cfg_crc32 = get_field(config['decode'], HARDWARE.ESP, 'cfg_crc32', cfg_crc32_fielddef, raw=True, ignoregroup=True)
    else:
        cfg_crc32 = get_settingcrc32(config['decode'][:config['info']['template_size']])

    # get config timestamp
    cfg_timestamp_fielddef = config['info']['template'].get('cfg_timestamp', None)
    if cfg_timestamp_fielddef is not None:
        cfg_timestamp = get_field(config['decode'], HARDWARE.ESP, 'cfg_timestamp', cfg_timestamp_fielddef, raw=True, ignoregroup=True)
    else:
        cfg_timestamp = int(time.time())

    if cfg_crc32_fielddef is not None:
        if cfg_crc32 != get_settingcrc32(config['decode'][:config['info']['template_size']]):
            log(ExitCode.DATA_CRC_ERROR, f"Data CRC32 error, read 0x{cfg_crc32:8x} should be 0x{get_settingcrc32(config['decode'][:config['info']['template_size']]):8x}", type_=LogType.WARNING, line=lineno())
    elif cfg_crc_fielddef is not None:
        if cfg_crc != get_settingcrc(config['decode'][:config['info']['template_size']]):
            log(ExitCode.DATA_CRC_ERROR, f"Data CRC error, read 0x{cfg_crc:4x} should be 0x{get_settingcrc(config['decode'][:config['info']['template_size']]):4x}", type_=LogType.WARNING, line=lineno())

    # get valuemapping
    if raw:
        valuemapping = get_field(config['decode'], config['info']['hardware'], None, (HARDWARE.ESP, config['info']['template'], 0, (None, None, (VIRTUAL, None))), ignoregroup=True, converter=False)
    else:
        valuemapping = get_field(config['decode'], config['info']['hardware'], None, (HARDWARE.ESP, config['info']['template'], 0, (None, None, (VIRTUAL, None))), ignoregroup=False)
        # remove keys having empty object
        if valuemapping is not None:
            for key in {k: v for k, v in valuemapping.items() if isinstance(v, (dict, list, tuple)) and len(valuemapping[k]) == 0}:
                valuemapping.pop(key, None)

    # get possible setting files
    if config_has_settings_header(config['encode']) and (raw or is_filtergroup("Settings")):
        try:
            cfg = config['decode'][config['info']['template_size']:]
        except (KeyError, TypeError):
            cfg = bytearray()
        valuemapping['settings'] = setting2mapping(cfg, config)

    # add header info
    valuemapping['header'] = {
        'timestamp':datetime.fromtimestamp(cfg_timestamp, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
        'data': {
            'crc':      hex(get_settingcrc(config['decode'][:config['info']['template_size']])),
            'size':     len(config['decode']),
        },
        'template': {
            'version':  {'name':get_versionstr(config['info']['template_version']),
                         'id':hex(config['info']['template_version'])},
            'crc':      hex(cfg_crc),
        },
        'env': {
            'platform': platform.platform(),
            'system': f'{platform.system()} {platform.machine()} {platform.release()} {platform.version()}',
            'python': platform.python_version(),
            'script': f"{os.path.basename(__file__)} v{METADATA['VERSION_BUILD']}"
        }
    }
    if state.ARGS.debug:
        valuemapping['header']['env'].update({'param': {}})
        for key, arg_value in vars(state.ARGS).items():
            if str(key) != 'password':
                valuemapping['header']['env']['param'].update({str(key): arg_value})

    if cfg_crc_fielddef is not None and cfg_size is not None:
        valuemapping['header']['template'].update({'size': cfg_size})
    if cfg_crc32_fielddef is not None:
        valuemapping['header']['template'].update({'crc32': hex(cfg_crc32)})
        valuemapping['header']['data'].update({'crc32': hex(get_settingcrc32(config['decode'][:config['info']['template_size']]))})
    if config['info']['version'] != 0x0:
        valuemapping['header']['data'].update({'version': {'name':get_versionstr(config['info']['version']),
                                                           'id':hex(config['info']['version'])}})
    cfg_hardware_def = config['info']['template'].get('config_version', None)
    if cfg_hardware_def is not None:
        cfg_hardware = get_field(config['decode'], HARDWARE.ESP, 'config_version', cfg_hardware_def, raw=True, ignoregroup=True)
        valuemapping['header']['data'].update({'hardware': HARDWARE.str(cfg_hardware)})

    return valuemapping

def mapping2bin(config, jsonconfig, filename=""):
    """
    Encodes into binary data stream

    @param config: dict
        'encode': encoded config data
        "decode": decoded config data
        "mapping": mapped config data
        'info': dict about config data (see get_config_info())
    @param jsonconfig:
        restore data mapping
    @param filename:
        name of the restore file (for error output only)

    @return:
        changed binary config data (decrypted) or None on error
    """
    # make empty binarray array
    _buffer = bytearray()
    # add data
    _buffer.extend(config['decode'])

    if config['info']['template'] is not None:
        # iterate through restore data mapping
        for name, data in jsonconfig.items():
            if 'settings' == name:
                # merge existing driver config with the given from map
                _buffer = mapping2setting(_buffer, data, config)
            else:
                # key must exist in both dict
                setting_fielddef = config['info']['template'].get(name, None)
                if setting_fielddef is not None:
                    # skip unchanged values: several keys may map to the same bytes (e.g. keeloq_* and marbella_*/wizmote_comm_id,
                    # which are a union in Tasmota), an unchanged key must not overwrite the change of another key
                    try:
                        unchanged = get_field(config['decode'], config['info']['hardware'], name, setting_fielddef) == data
                    except (KeyError, IndexError, TypeError, ValueError, struct.error):
                        unchanged = False
                    if unchanged:
                        continue
                    set_field(_buffer, config['info']['hardware'], name, setting_fielddef, data, addroffset=0, filename=filename)
                else:
                    if name != 'header':
                        log(ExitCode.RESTORE_DATA_ERROR, f"Restore file '{filename}' contains obsolete name '{name}', skipped", type_=LogType.WARNING)

        # CRC32 calc takes precedence over CRC
        cfg_crc32_setting = config['info']['template'].get('cfg_crc32', None)
        if cfg_crc32_setting is not None:
            crc32 = get_settingcrc32(_buffer[:config['info']['template_size']])
            struct.pack_into(cfg_crc32_setting[1], _buffer, cfg_crc32_setting[2], crc32)
        else:
            cfg_crc_setting = config['info']['template'].get('cfg_crc', None)
            if cfg_crc_setting is not None:
                crc = get_settingcrc(_buffer[:config['info']['template_size']])
                struct.pack_into(cfg_crc_setting[1], _buffer, cfg_crc_setting[2], crc)
        return _buffer

    log(ExitCode.UNSUPPORTED_VERSION, f"File '{filename}', Tasmota configuration version v{get_versionstr(config['info']['version'])} not supported", type_=LogType.WARNING)

    return None

def mapping2cmnd(config):
    """
    Encodes mapping data into Tasmota command mapping

    @param config: dict
        'encode': encoded config data
        "decode": decoded config data
        "mapping": mapped config data
        'info': dict about config data (see get_config_info())

    @return:
        Tasmota command mapping {group: [cmnd <,cmnd <,...>>]}
    """
    cmnds = {}
    # iterate through restore data mapping
    for name, mapping in config['groupmapping'].items():
        # key must exist in both dict
        setting_fielddef = config['info']['template'].get(name, None)
        if setting_fielddef is not None:
            cmnds = set_cmnd(cmnds, config['info']['hardware'], name, setting_fielddef, config['groupmapping'], mapping, addroffset=0)
        else:
            if name != 'header' and name != 'settings':
                log(ExitCode.RESTORE_DATA_ERROR, f"Restore file contains obsolete name '{name}', skipped", type_=LogType.WARNING)
    # cleanup duplicates
    for key in list(cmnds):
        cmnds[key] = list(dict.fromkeys(cmnds[key]))

    return cmnds
