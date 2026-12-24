"""Output formatting and file naming."""

import itertools
import json
import os.path
import re
import struct
from enum import StrEnum

from decode_config import state
from decode_config.codec import config_has_settings_header, get_templatesizes, get_versionstr
from decode_config.constants import BINARYFILE_MAGIC
from decode_config.models import FieldDef
from decode_config.net import get_http_parts
from decode_config.options import Options, SourceKind
from decode_config.transports.http import get_tasmotahostname


class FileType(StrEnum):
    """Kind of file recognised as a restore source."""

    FILE_NOT_FOUND = 'file not found'
    DMP = 'dmp'
    JSON = 'json'
    BIN = 'bin'
    UNKNOWN = 'unknown'
    INCOMPLETE_JSON = 'incomplete json'
    INVALID_JSON = 'invalid json'
    INVALID_BIN = 'invalid bin'


def get_jsonstr(configmapping: dict[str, object], options: Options) -> str:
    """

    JSON text of a decoded configuration mapping.

    """
    mapping = {key: value for key, value in configmapping.items() if options.jsonheader or key != 'header'}

    # uppercase keys are lowercased for the sorted output and restored in the JSON text afterwards
    lowered = {key: key.lower() for key in mapping if key[0].isupper()}
    for key, lower in lowered.items():
        mapping[lower] = mapping.pop(key)

    jsonindent = options.jsonindent
    json_output = json.dumps(
        mapping,
        ensure_ascii=False,
        sort_keys=options.jsonsort,
        indent=None if jsonindent is None or jsonindent < 0 else jsonindent,
        separators=(',', ':') if options.jsoncompact else (', ', ': '),
    )
    for key, lower in lowered.items():
        json_output = json_output.replace(f'"{lower}"', f'"{key}"')

    return json_output


def get_grouplist(setting: dict[str, FieldDef]) -> list[str]:
    """

    Group names used by the settings of a template, sorted.

    """
    groups = set()

    for fielddef in setting.values():
        group = fielddef.data.command.group if fielddef.data.command else None
        if group:
            groups.add(group.title())
        if isinstance(fielddef.format, dict):
            groups.update(get_grouplist(fielddef.format))

    return sorted(groups)


def get_filetype(filename: str) -> FileType:
    """

    Kind of restore file a filename holds.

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
                elif size in sizes:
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


def namepart(value: object) -> str:
    """

    Configuration value as a printable, underscore separated file name part.

    """
    if value == '':
        return ''

    text = "".join(itertools.islice((char for char in str(value) if char.isprintable()), 256))
    return re.sub('_{2,}', '_', text).replace(' ', '_')


def hostpart(value: object) -> str:
    """

    Host name or topic as a file name part, kept as-is when it is a Tasmota name template.

    """
    if value == '':
        return ''
    if '%' in str(value):
        return str(value)

    return re.sub('_{2,}', '_', re.sub('[^0-9a-zA-Z]', '_', str(value)).strip('_'))


def make_filename(filename: str, filetype: FileType | None, configmapping: dict[str, object]) -> str:
    """

    File name with the configuration placeholders replaced.

    `@v` is the Tasmota version, `@f` the friendly name, `@d` the device name, `@h` the
    hostname, `@H` the hostname read from a http source, `@F` the file name requested from
    a mqtt source and `@t` the mqtt topic.

    """
    try:
        versionid = configmapping['header']['data']['version']['id']
    except (KeyError, TypeError):
        versionid = configmapping.get('version', '')
    config_version = '' if versionid == '' else get_versionstr(int(str(versionid), 0))

    config_friendlyname = configmapping.get('friendlyname', '')
    if config_friendlyname != '':
        config_friendlyname = namepart(config_friendlyname[0])

    config_devicename = namepart(configmapping.get('devicename', ''))
    config_hostname = hostpart(configmapping.get('hostname', ''))
    config_topic = hostpart(configmapping.get('mqtt_topic', ''))

    device_hostname = ''
    if '@H' in filename and state.OPTIONS.source_kind is SourceKind.HTTP:
        _, http_host, http_port, http_username, http_password = get_http_parts()
        device_hostname = get_tasmotahostname(http_host, http_port, username=http_username, password=http_password) or ''

    filesource = ''
    if '@F' in filename and state.OPTIONS.source_kind is SourceKind.MQTT:
        filesource = state.OPTIONS.source.strip().rstrip('.dmp')

    dirname = os.path.normpath(os.path.dirname(filename))
    name, ext = os.path.splitext(os.path.basename(filename))

    # make a valid filename
    name = name.translate(dict((ord(char), None) for char in r'\/*?:"<>|')).replace(' ', '_')

    # append extension based on filetype if not given
    ext = ext[1:] if ext.startswith('.') else ext
    if filetype not in (None, FileType.FILE_NOT_FOUND) and state.OPTIONS.extension and (len(ext) < 2 or all(char.isdigit() for char in ext)):
        ext = filetype.lower()

    name_ext = f"{name}.{ext}" if ext else name
    filename = os.path.join(dirname, name_ext)

    filename = filename.replace('@v', config_version)
    filename = filename.replace('@d', config_devicename)
    filename = filename.replace('@f', config_friendlyname)
    filename = filename.replace('@h', config_hostname)
    filename = filename.replace('@H', device_hostname)
    filename = filename.replace('@F', filesource)
    filename = filename.replace('@t', config_topic)

    return filename
