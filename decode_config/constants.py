"""Static metadata and Tasmota constants."""

import builtins
import socket
import struct
import textwrap
import time

from corio.path.path import PackagePaths

PACKAGE = PackagePaths()

VERSION = PACKAGE.metadata.version
DESCRIPTION = PACKAGE.metadata.description
AUTHOR = PACKAGE.metadata.org_friendly

# Tasmota constant
CONFIG_FILE_XOR = 0x5A
BINARYFILE_MAGIC = 0x63576223
MAX_BACKLOG = 30
MAX_BACKLOGLEN = 320
MQTT_MESSAGE_MAX_SIZE = 700
MQTT_TIMEOUT = 5000
HTTP_TIMEOUT = (5, 30)     # requests timeout in seconds: (connect, read)
MQTT_FILETYPE = 2
TASM_FILE_SETTINGS = '/.settings'
# exceptions raised by the Unishox (de)compressor on malformed data
UNISHOX_ERRORS = (IndexError, KeyError, TypeError, ValueError)
# builtins allowed within eval'ed converter/validate expressions of the settings table
# (everything else like open, __import__, exec, eval, getattr ... is not available there)
EVAL_BUILTINS = {name: getattr(builtins, name) for name in (
    'abs', 'bool', 'chr', 'enumerate', 'float', 'format', 'hex', 'int', 'len',
    'list', 'max', 'min', 'ord', 'range', 'round', 'str')}

# decode-config constant
STR_CODING = 'utf-8'
HIDDEN_PASSWORD = '********'
INTERNAL = 'Internal'
VIRTUAL = '*'
SETTINGVAR = '$SETTINGVAR'
SIMULATING = "* Simulating "

DEFAULT_PORT_HTTP = 80
DEFAULT_PORT_HTTPS = 443
DEFAULT_PORT_MQTT = 1883
DEFAULT_PORT_MQTTS = 8883

# ----------------------------------------------------------------------
# Tasmota configuration data definition
# ----------------------------------------------------------------------
# global objects used by eval(<tasmotacmnd>)
SETTING_OBJECTS = {
    'socket': socket,
    'struct': struct,
    'time': time,
    'textwrap': textwrap
}

# Tasmota driver/sensor setting files (stored in the Tasmota filesystem and appended to the 4096 bytes config).
# The file structures are defined in the SETTING_x dicts like the config data itself (key = filename, e.g. '/.drvset003',
# format = dict of the struct members with addresses relative to the file start). See SETTING_13_0_0_2 and following.
# Each file is a C struct starting with 'uint32_t crc32' (CRC over the remaining bytes) and 'uint16_t version';
# the crc32 is recalculated on restore. A file is only decoded if its size matches the struct size of the used SETTING.
TASM_FILE_JSON_DRIVER = '/.drvset000'    # xdrv_50_filesystem: plain JSON text file, not a struct
