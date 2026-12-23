"""Compatibility re-export of the module API."""

from decode_config.backuprestore import backup, restore
from decode_config.cli import main, output_tasmotacmnds, parseargs
from decode_config.codec import config_has_settings_header, config_settings_size, decrypt_encrypt, get_cfgcrc32, get_config_info, get_settingcrc, get_settingcrc32, get_templatesizes, get_versionstr
from decode_config.constants import BINARYFILE_MAGIC, CONFIG_FILE_XOR, DEFAULTS, DEFAULT_PORT_HTTP, DEFAULT_PORT_HTTPS, DEFAULT_PORT_MQTT, DEFAULT_PORT_MQTTS, EVAL_BUILTINS, HIDDEN_PASSWORD, HTTP_TIMEOUT, INTERNAL, MAX_BACKLOG, MAX_BACKLOGLEN, METADATA, MQTT_FILETYPE, MQTT_MESSAGE_MAX_SIZE, MQTT_MODULE, MQTT_TIMEOUT, PROG, SETTINGVAR, SETTING_OBJECTS, SIMULATING, SSL_MODULE, STR_CODING, TASM_FILE_JSON_DRIVER, TASM_FILE_SETTINGS, UNISHOX_ERRORS, VIRTUAL
from decode_config.converters import cmnd_converter, isscript, read_converter, rulesread, ruleswrite, scriptread, scriptwrite, write_converter
from decode_config.errors import ExitCode
from decode_config.fielddef import bitsread, exec_function, get_fielddef, get_fieldlength, get_fieldminmax, get_formatcount, get_formattype, get_strindex, get_subfielddef, validate_value
from decode_config.fields import get_field, get_fieldvalue, is_filtergroup, set_cmnd, set_field, set_fieldvalue
from decode_config.formats import FileType, get_filetype, get_grouplist, get_jsonstr, make_filename
from decode_config.hardware import HARDWARE, Hardware, Esp
from decode_config.helpers import float32read, passwordread, passwordwrite, pick_fields, safe_eval
from decode_config.logs import LogType, lineno, log, shorthelp
from decode_config.mapping import bin2mapping, mapping2bin, mapping2cmnd
from decode_config.models import ConfigInfo, Header, HeaderData, HeaderEnvironment, HeaderTemplate, Version
from decode_config.net import get_content_type, get_http_parts, get_mqtt_parts, make_url, mask_password
from decode_config.settingfiles import drvfile2json, json2drvfile, load_tasmotaconfig, mapping2setting, setting2files, setting2mapping, settingfile_decode, settingfile_fielddef
from decode_config.settings import SETTINGS, check_setting_definition
from decode_config.state import ARGS, CONFIG, EXIT_CODE, PARSER
from decode_config.transports.http import get_tasmotaconfig, get_tasmotahostname, pull_http, push_http
from decode_config.transports.mqtt import mqtt_maketopic, pull_mqtt, push_mqtt
from decode_config.unishox import Unishox
