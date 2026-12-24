"""High level entry points of the decode-config API."""

from __future__ import annotations

import shutil
import textwrap

from corio import strings

from decode_config import state
from decode_config.codec import config_has_settings_header, config_settings_size, decrypt_encrypt, get_config_info, get_versionstr
from decode_config.errors import ConfigError, ExitCode
from decode_config.hardware import HARDWARE
from decode_config.logs import LogType, log
from decode_config.mapping import bin2mapping
from decode_config.models import ConfigInfo
from decode_config.options import Options, SourceKind
from decode_config.settingfiles import load_tasmotaconfig
from decode_config.settings import SETTINGS, check_setting_definition
from decode_config.transports.http import pull_http
from decode_config.transports.mqtt import pull_mqtt


def load(options: Options) -> bytes:
    """

    Read the still encrypted configuration data of the source given in the options.

    """
    state.OPTIONS = options
    if options.source is None:
        raise ConfigError(ExitCode.ARGUMENT_ERROR, "I am confused! No configuration source was given")

    if options.source_kind is SourceKind.FILE:
        return load_tasmotaconfig(options.source_path)
    if options.source_kind is SourceKind.HTTP:
        return pull_http()
    return pull_mqtt()


def decrypt_settings(config: dict[str, object]) -> None:
    """

    Split a possible settings file header from the encoded data and decrypt the settings.

    """
    encode = config['encode']
    if not config_has_settings_header(encode):
        config['header'] = None
        config['decode'] = decrypt_encrypt(encode, has_header=False)
        return

    config['header'] = encode[0:16]
    config['decode'] = decrypt_encrypt(encode[16:], has_header=True)
    size = config_settings_size(encode)
    if len(config['decode']) > size:
        # a larger image may still be processed
        log(msg=f"Number of bytes read does not match with header information - read {len(config['decode'])}, expected {size} byte", type_=LogType.WARNING)
    if len(config['decode']) < size:
        raise ConfigError(ExitCode.DATA_SIZE_MISMATCH, f"Number of bytes read does not match with header information, to small to process - read {len(config['decode'])}, expected {size} byte")


def check_version(info: ConfigInfo, options: Options) -> None:
    """

    Warn when the configuration data is newer than the newest supported Tasmota version.

    """
    supported_version = max(SETTINGS, key=lambda template: template.version).version
    if info.version <= supported_version or options.forceversion:
        return

    columns = shutil.get_terminal_size().columns - 16
    warning = "\n           ".join(textwrap.wrap(strings.trim(f"""
        Tasmota configuration data v{get_versionstr(info.version)} currently unsupported!
        The read configuration data is newer than the last supported v{get_versionstr(supported_version)} by this program.
        Newer Tasmota versions may contain changed data structures so that the data with
        older versions may become incompatible. You can force proceeding at your own risk
        by setting the 'forceversion' option. Be warned: Forcing can lead to unpredictable
        results for your Tasmota device. In the worst case, your Tasmota device will not
        respond and you will have to flash it again using the serial interface. If you are
        unsure and do not know the changes in the configuration structure, you may be able
        to use the development version of this program.
    """), columns))
    raise ConfigError(ExitCode.UNSUPPORTED_VERSION, warning)


def decode(options: Options) -> dict[str, object]:
    """

    Load, decrypt and map the Tasmota configuration given by the options.

    """
    if options.debug:
        check_setting_definition()

    state.CONFIG['encode'] = load(options)
    if not state.CONFIG['encode']:
        raise ConfigError(ExitCode.FILE_READ_ERROR, f"Unable to read configuration data from '{options.source}'")

    decrypt_settings(state.CONFIG)
    state.CONFIG['info'] = get_config_info(state.CONFIG['decode'])

    info = state.CONFIG['info']
    if options.verbose:
        log(msg=f"'{options.source}' is using Tasmota v{get_versionstr(info.version)} on {HARDWARE.str(info.hardware)}", type_=LogType.INFO)
    check_version(info, options)

    # the raw mapping is decoded first because the function macros of the second pass need its values
    state.CONFIG['valuemapping'] = bin2mapping(state.CONFIG, raw=True)
    state.CONFIG['groupmapping'] = bin2mapping(state.CONFIG, raw=False)

    return state.CONFIG
