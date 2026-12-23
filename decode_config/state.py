"""Mutable program state shared by the modules."""

import argparse
from decode_config.constants import DEFAULTS
from decode_config.errors import ExitCode
PARSER = None
# program arguments, replaced by the result of parseargs() - until then only the values used by log() are available
ARGS = argparse.Namespace(version=None, ignorewarning=DEFAULTS['common']['ignorewarning'])
EXIT_CODE = ExitCode.OK

# CONFIG map
# 'encode'          binary - raw (XOR encoded) configuration data incl. possible file tar header and files
# 'decode'          binary - encoded configuration data (without tar header/files)
# 'header'          binary - raw config file tar file header if any, otherwise None
# 'settings'        map    - appended setting files: filename and decoded (see '/.drvsetNNN' definitions in SETTING_x) or base64 file data
# 'info'            map    - info about device and used configuration data template
#   'hardware'          int - ESP hardware type (see class Esp)
#   'version'           int - Tasmota version
#   'template_version'  int - Template version used for this Tasmota version
#   'template_size'     int - configuration data size used for this Tasmota version
# 'valuemapping'     map - full configuration data (with raw values)
# 'groupmapping'     map - grouped configuration data (filtered by possible functions)
CONFIG = {}
