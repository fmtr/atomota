"""Mutable program state shared by the modules."""

from decode_config.options import Options

# options of the current run, replaced by the Options instance given to decode()
OPTIONS = Options()

# CONFIG map
# 'encode'          binary - raw (XOR encoded) configuration data incl. possible file tar header and files
# 'decode'          binary - encoded configuration data (without tar header/files)
# 'header'          binary - raw config file tar file header if any, otherwise None
# 'info'            map    - info about device and used configuration data template
#   'hardware'          int - ESP hardware type (see class Esp)
#   'version'           int - Tasmota version
#   'template_version'  int - Template version used for this Tasmota version
#   'template_size'     int - configuration data size used for this Tasmota version
# 'valuemapping'     map - full configuration data (with raw values)
# 'groupmapping'     map - grouped configuration data (filtered by possible functions)
# both mappings carry:
#   'header'          map - size, version, checksums and timestamp of the configuration data
#   'settings'        map - appended setting files: filename and decoded (see '/.drvsetNNN' definitions in SETTING_x) or base64 file data
CONFIG = {}
