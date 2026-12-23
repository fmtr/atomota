"""Output formatting and file naming."""

import itertools
import json
import os.path
import re
import struct
from enum import StrEnum
from decode_config.codec import config_has_settings_header, get_templatesizes, get_versionstr
from decode_config.constants import BINARYFILE_MAGIC, SETTINGVAR
from decode_config.fielddef import get_fielddef
from decode_config.net import get_http_parts
from decode_config.transports.http import get_tasmotahostname
from decode_config import state
def get_jsonstr(configmapping, jsonsort, jsonindent, jsoncompact, jsonheader=True):
    """
    Get JSON string output from config mapping

    @param configmapping:
        binary config data (decrypted)
    @param jsonsort:
        True: output of dictionaries will be sorted by key
        Uppercase and lowercase main keys remain unaffected
    @param jsonindent:
        pretty-printed JSON output indent level (<0 disables indent)
    @param jsoncompact:
        True: output of dictionaries will be compacted (no space after , and :)
    @param jsonheader:
        False: the key 'header' (information about the program run and the config data) is not part of the output

    @return:
        template sizes as list []
    """
    if not jsonheader:
        # work on a copy, the config mapping itself still contains the header
        configmapping = {key: value for key, value in configmapping.items() if key != 'header'}
    conv_keys = {}
    for key in list(configmapping):
        if key[0].isupper():
            conv_keys[key] = key.lower()
            configmapping[conv_keys[key]] = configmapping.pop(key)
    json_output = json.dumps(
        configmapping,
        ensure_ascii=False,
        sort_keys=jsonsort,
        indent=None if (jsonindent is None or state.ARGS.jsonindent < 0) else jsonindent,
        separators=(',', ':') if jsoncompact else (', ', ': ')
        )
    for str_ in conv_keys:
        json_output = json_output.replace('"'+conv_keys[str_]+'"', '"'+str_+'"')

    return json_output

def get_grouplist(setting):
    """
    Get all avilable group definition from setting

    @return:
        configargparse.parse_args() result
    """
    groups = set()

    for name in setting:
        if name != SETTINGVAR:
            dev = setting[name]
            format_, group = get_fielddef(dev, fields="format_, group")
            if group is not None and len(group) > 0:
                groups.add(group.title())
            if isinstance(format_, dict):
                subgroups = get_grouplist(format_)
                if subgroups is not None and len(subgroups) > 0:
                    for group in subgroups:
                        groups.add(group.title())

    groups = list(groups)
    groups.sort()
    return groups


class FileType(StrEnum):
    """
    File type returns
    """

    FILE_NOT_FOUND = 'file not found'
    DMP = 'dmp'
    JSON = 'json'
    BIN = 'bin'
    UNKNOWN = 'unknown'
    INCOMPLETE_JSON = 'incomplete json'
    INVALID_JSON = 'invalid json'
    INVALID_BIN = 'invalid bin'


def get_filetype(filename):
    """
    Get the FileType class member of a given filename

    @param filename:
        filename of the file to analyse

    @return:
        FileType class member
    """
    filetype = FileType.UNKNOWN

    # try filename
    try:
        with open(filename, "r") as file:
            try:
                # try reading as json
                json.load(file)
                filetype = FileType.JSON
            except ValueError as err:
                filetype = FileType.INVALID_JSON
                # not a valid json, get filesize and compare it with all possible sizes
                try:
                    size = os.path.getsize(filename)
                except OSError:
                    filetype = FileType.UNKNOWN

                header_format = '<L'
                sizes = get_templatesizes()
                with open(filename, "rb") as inputfile:
                    inputbin = inputfile.read()
                # data that can't be decoded as text and doesn't start like a JSON document (after optional BOM/whitespace)
                # is binary and not a JSON file with an unexpected encoding - UnicodeDecodeError is a ValueError
                if isinstance(err, UnicodeDecodeError) and not inputbin.lstrip(b'\xef\xbb\xbf\xff\xfe\x00 \t\r\n').startswith((b'{', b'[')):
                    filetype = FileType.INVALID_BIN
                if config_has_settings_header(inputbin):
                    if BINARYFILE_MAGIC in (struct.unpack(header_format, inputbin[-struct.calcsize(header_format):])[0],
                                            struct.unpack_from(header_format, inputbin, 0)[0]):
                        filetype = FileType.BIN
                    else:
                        filetype = FileType.DMP
                else:
                    # size is one of a dmp file size
                    if size in sizes:
                        filetype = FileType.DMP
                    elif size - struct.calcsize(header_format) in sizes:
                        # check if the binary file has the magic header
                        if BINARYFILE_MAGIC in (struct.unpack_from(header_format, inputbin, 0)[0],
                                                struct.unpack_from(header_format, inputbin, len(inputbin)-struct.calcsize(header_format))[0]):
                            filetype = FileType.BIN
                        else:
                            filetype = FileType.INVALID_BIN

    except (OSError, struct.error):
        filetype = FileType.FILE_NOT_FOUND

    return filetype

def make_filename(filename, filetype, configmapping):
    """
    Replace variables within a filename

    @param filename:
        original filename possible containing replacements:
        @v:
            Tasmota version from config data
        @f:
            friendlyname from config data
        @d:
            devicename from config data
        @h:
            hostname from config data
        @H:
            hostname from device (http source only)
        @F:
            configuration filename from MQTT request (mqtt source only)
        @t:
            topic from config data
    @param filetype:
        FileType.x object - creates extension if not None
    @param configmapping:
        binary config data (decrypted)

    @return:
        New filename with replacements
    """
    config_version = config_friendlyname = config_hostname = device_hostname = filesource = config_topic = ''

    try:
        config_version = configmapping['header']['data']['version']['id']
    except (KeyError, TypeError):
        config_version = configmapping.get('version', '')
    if config_version != '':
        config_version = get_versionstr(int(str(config_version), 0))
    config_friendlyname = configmapping.get('friendlyname', '')
    if config_friendlyname != '':
        config_friendlyname = re.sub('_{2,}', '_', "".join(itertools.islice((c for c in str(config_friendlyname[0]) if c.isprintable()), 256))).replace(' ', '_')
    config_devicename = configmapping.get('devicename', '')
    if config_devicename != '':
        config_devicename = re.sub('_{2,}', '_', "".join(itertools.islice((c for c in str(config_devicename) if c.isprintable()), 256))).replace(' ', '_')
    config_hostname = configmapping.get('hostname', '')
    if config_hostname != '':
        if str(config_hostname).find('%') < 0:
            config_hostname = re.sub('_{2,}', '_', re.sub('[^0-9a-zA-Z]', '_', str(config_hostname)).strip('_'))
    if filename.find('@H') >= 0 and state.ARGS.httpsource is not None:
        _, http_host, http_port, http_username, http_password = get_http_parts()
        device_hostname = get_tasmotahostname(http_host, http_port, username=http_username, password=http_password)
        if device_hostname is None:
            device_hostname = ''
    if filename.find('@F') >= 0 and state.ARGS.mqttsource is not None and state.ARGS.filesource is not None:
        filesource = state.ARGS.filesource.strip().rstrip('.dmp')
    config_topic = configmapping.get('mqtt_topic', '')
    if config_topic != '':
        if str(config_topic).find('%') < 0:
            config_topic = re.sub('_{2,}', '_', re.sub('[^0-9a-zA-Z]', '_', str(config_topic)).strip('_'))

    dirname = basename = ext = ''

    # split file parts
    dirname = os.path.normpath(os.path.dirname(filename))
    basename = os.path.basename(filename)
    name, ext = os.path.splitext(basename)

    # make a valid filename
    try:
        name = name.translate(dict((ord(char), None) for char in r'\/*?:"<>|'))
    except (AttributeError, TypeError):
        pass
    name = name.replace(' ', '_')

    # append extension based on filetype if not given
    if len(ext) != 0 and ext[0] == '.':
        ext = ext[1:]
    if filetype not in (None, FileType.FILE_NOT_FOUND) and state.ARGS.extension and (len(ext) < 2 or all(c.isdigit() for c in ext)):
        ext = filetype.lower()

    # join filename + extension
    if len(ext) != 0:
        name_ext = name+'.'+ext
    else:
        name_ext = name

    # join path and filename
    try:
        filename = os.path.join(dirname, name_ext)
    except (AttributeError, TypeError):
        pass

    filename = filename.replace('@v', config_version)
    filename = filename.replace('@d', config_devicename)
    filename = filename.replace('@f', config_friendlyname)
    filename = filename.replace('@h', config_hostname)
    filename = filename.replace('@H', device_hostname)
    filename = filename.replace('@F', filesource)
    filename = filename.replace('@t', config_topic)

    return filename
