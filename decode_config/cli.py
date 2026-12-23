"""Command line entry point."""

import configargparse
from datetime import datetime, timezone
from paho.mqtt import client as mqtt
import os.path
import platform
import re
import sys
import textwrap
import urllib
from decode_config.backuprestore import backup, restore
from decode_config.codec import config_has_settings_header, config_settings_size, decrypt_encrypt, get_config_info, get_versionstr
from decode_config.constants import DEFAULTS, MAX_BACKLOG, MAX_BACKLOGLEN, METADATA, MQTT_MODULE, PROG, SSL_MODULE, VIRTUAL
from decode_config.errors import ExitCode
from decode_config.formats import FileType, get_filetype, get_grouplist, get_jsonstr
from decode_config.hardware import HARDWARE
from decode_config.logs import LogType, lineno, log, shorthelp
from decode_config.mapping import bin2mapping, mapping2cmnd
from decode_config.settingfiles import load_tasmotaconfig
from decode_config.settings import SETTINGS, check_setting_definition
from decode_config.transports.http import pull_http
from decode_config.transports.mqtt import pull_mqtt
from decode_config import state
def output_tasmotacmnds(tasmotacmnds):
    """
    Print Tasmota command mapping

    @param tasmotacmnds:
        Tasmota command mapping {group: [cmnd <,cmnd <,...>>]}
    """
    def output_tasmotasubcmnds(cmnds, sort_=False):
        # check if cmnds contains concatenated rules
        reg = re.compile(r'Rule[1-3]\s*[+]')
        concated_rules = any(reg.match(line) for line in cmnds)

        if state.ARGS.cmndusebacklog:

            # search for counting cmnds
            regexp = r'^(\w+)\d{1,3}\s+\S*'
            reg = re.compile(regexp)
            cmnds_counting = list(dict.fromkeys(list(re.search(regexp, item)[1] for item in cmnds if reg.match(item))))

            # iterate through counting commands
            for cmnd in cmnds_counting:

                # get origin commands from counting matchs
                reg = re.compile(cmnd+r'\d{1,3}\s+\S*')
                backlog_cmnds = list(filter(reg.match, cmnds))

                # join cmnds with attend Tasmota Backlog limitations
                i = 0
                backlog = "Backlog "
                for backlog_cmnd in backlog_cmnds:
                    # use Backlog for all except concatenated rules
                    if not (concated_rules and re.search(r'Rule[1-3]{1}\s+[^0-9]', backlog_cmnd) is not None):
                        # take into account of max backlog limits
                        if i >= MAX_BACKLOG or (len(backlog)+len(backlog_cmnd)+1) > MAX_BACKLOGLEN:
                            cmnds.append(backlog)
                            i = 0
                            backlog = "Backlog "
                        if i > 0:
                            backlog += ";"
                        backlog += backlog_cmnd
                        cmnds.remove(backlog_cmnd)
                        i += 1
                if i > 0:
                    cmnds.append(backlog)
        if concated_rules:
            # do not sort group containing concatenated rules
            sort_ = False
        for cmnd in sorted(cmnds, key=lambda cmnd: [int(c) if c.isdigit() else c for c in re.split(r'(\d+)', cmnd)]) if sort_ else cmnds:
            print(f"{' ' * state.ARGS.cmndindent}{cmnd}")

    groups = get_grouplist(state.CONFIG['info']['template'])

    if state.ARGS.cmndgroup:
        for group in groups:
            if group.title() in (groupname.title() for groupname in tasmotacmnds):
                cmnds = tasmotacmnds[group]
                print()
                print(f"# {group}:")
                output_tasmotasubcmnds(cmnds, state.ARGS.cmndsort)

    else:
        cmnds = []
        for group in groups:
            if group.title() in (groupname.title() for groupname in tasmotacmnds):
                cmnds.extend(tasmotacmnds[group])
        output_tasmotasubcmnds(cmnds, state.ARGS.cmndsort)

def parseargs():
    """
    Program argument parser

    @return:
        configargparse.parse_args() result
    """
    class HelpFormatter(configargparse.HelpFormatter):
        """
        Class for customizing the help output
        """

        def _format_action_invocation(self, action):
            """
            Reformat multiple metavar output
                -d <host>, --device <host>, --host <host>
            to single output
                -d, --device, --host <host>
            """

            orgstr = configargparse.HelpFormatter._format_action_invocation(self, action)
            if orgstr and orgstr[0] != '-': # only optional arguments
                return orgstr
            res = getattr(action, '_formatted_action_invocation', None)
            if res:
                return res

            options = orgstr.split(', ')
            if len(options) <= 1:
                action._formatted_action_invocation = orgstr    # pylint: disable=protected-access
                return orgstr

            return_list = []
            for option in options:
                meta = ""
                arg = option.split(' ')
                if len(arg) > 1:
                    meta = arg[1]
                return_list.append(arg[0])
            if len(meta) > 0 and len(return_list) > 0:
                return_list[len(return_list)-1] += " "+meta
            action._formatted_action_invocation = ', '.join(return_list)    # pylint: disable=protected-access
            return action._formatted_action_invocation  # pylint: disable=protected-access

    state.PARSER = configargparse.ArgumentParser(description='Backup/Restore Tasmota configuration data.',
                                           epilog='The arguments -s <filename|host|url> must be given.',
                                           add_help=False,
                                           formatter_class=lambda prog: HelpFormatter(prog))    # pylint: disable=unnecessary-lambda


    source = state.PARSER.add_argument_group('Source',
                                       'Read/Write Tasmota configuration from/to')
    source_help_mqtt = "and 'mqtt(s)' for Tasmota MQTT transport ('mqtts' uses a TLS connection to MQTT server)" if MQTT_MODULE else ""
    source.add_argument('-s', '--source',
                        metavar='<filename|host|url>',
                        dest='source',
                        default=DEFAULTS['source']['source'],
                        help=f"source used for the Tasmota configuration (default: {DEFAULTS['source']['source']}), the source parameter is mandatory. "
                        "Specify source type, path, file, user, password, hostname, port and topic at once as an URL. "
                        "The URL must be in the form 'scheme://[username[:password]@]host[:port][/topic]|pathfile' "
                        "where 'scheme' is 'file' for a tasmota binary config file, 'http' for a Tasmota HTTP web connection "
                        f"{source_help_mqtt}")
    source.add_argument('-f', '--file', dest='filesource', default=DEFAULTS['source']['filesource'], help=configargparse.SUPPRESS)
    source.add_argument('--tasmota-file', dest='filesource', help=configargparse.SUPPRESS)
    source.add_argument('-d', '--device', dest='httpsource', default=DEFAULTS['source']['httpsource'], help=configargparse.SUPPRESS)
    source.add_argument('-m', '--mqtt', dest='mqttsource', default=DEFAULTS['source']['mqttsource'], help=configargparse.SUPPRESS)
    source.add_argument('--host', dest='httpsource', help=configargparse.SUPPRESS)
    source.add_argument('-P', '--port', dest='port', default=DEFAULTS['source']['port'], help=configargparse.SUPPRESS)
    source.add_argument('-u', '--username', dest='username', default=DEFAULTS['source']['username'], help=configargparse.SUPPRESS)
    source.add_argument('-p', '--password',
                        metavar='<password>',
                        dest='password',
                        default=DEFAULTS['source']['password'],
                        help="Web server password on HTTP source (set by Tasmota 'WebPassword' command), "
                        f"MQTT server password in MQTT source (set by Tasmota 'MqttPassword' command) (default: {DEFAULTS['source']['password']})")

    mqtt = state.PARSER.add_argument_group('MQTT' if MQTT_MODULE else None,
                                     'MQTT transport settings' if MQTT_MODULE else None)
    mqtt.add_argument('--fulltopic',
                      metavar='<topic>',
                      dest='fulltopic',
                      default=DEFAULTS['source']['fulltopic'],
                      help=f"Optional MQTT transport fulltopic used for accessing Tasmota device (default: {DEFAULTS['source']['fulltopic']})" if MQTT_MODULE else configargparse.SUPPRESS)
    mqtt.add_argument('--cafile',
                      metavar='<file>',
                      dest='cafile',
                      default=DEFAULTS['source']['cafile'],
                      help=f"Enables SSL/TLS connection: path to a or filename of the Certificate Authority certificate files that are to be treated as trusted by this client (default {DEFAULTS['source']['cafile']})" if SSL_MODULE and MQTT_MODULE else configargparse.SUPPRESS)
    mqtt.add_argument('--certfile',
                      metavar='<file>',
                      dest='certfile',
                      default=DEFAULTS['source']['certfile'],
                      help=f"Enables SSL/TLS connection: filename of a PEM encoded client certificate file (default {DEFAULTS['source']['certfile']})" if SSL_MODULE and MQTT_MODULE else configargparse.SUPPRESS)
    mqtt.add_argument('--keyfile',
                      metavar='<file>',
                      dest='keyfile',
                      default=DEFAULTS['source']['keyfile'],
                      help=f"Enables SSL/TLS connection: filename of a PEM encoded client private key file (default {DEFAULTS['source']['keyfile']})" if SSL_MODULE and MQTT_MODULE else configargparse.SUPPRESS)
    mqtt.add_argument('--insecure',
                      dest='insecure',
                      action='store_true',
                      default=DEFAULTS['source']['insecure'],
                      help=f"suppress verification of the MQTT server hostname in the server certificate (default {DEFAULTS['source']['insecure']})" if SSL_MODULE and MQTT_MODULE else configargparse.SUPPRESS)
    mqtt.add_argument('--keepalive',
                      metavar='<sec>',
                      dest='keepalive',
                      type=int,
                      default=DEFAULTS['source']['keepalive'],
                      help=f"keepalive timeout for the client (default {DEFAULTS['source']['keepalive']})" if MQTT_MODULE else configargparse.SUPPRESS)

    backres = state.PARSER.add_argument_group('Backup/Restore',
                                        'Backup & restore specification')
    backres.add_argument('-i', '--restore-file',
                         metavar='<restorefile>',
                         dest='restorefile',
                         default=DEFAULTS['backup']['backupfile'],
                         help=f"file to restore configuration from (default: {DEFAULTS['backup']['restorefile']}). Replacements: @v=firmware version from config, @d=devicename, @f=friendlyname1, @h=hostname from config, @H=device hostname (http source only), @t=topic")
    backres.add_argument('-o', '--backup-file',
                         metavar='<backupfile>',
                         dest='backupfile',
                         action='append',
                         default=DEFAULTS['backup']['backupfile'],
                         help=f"file to backup configuration to, can be specified multiple times (default: {DEFAULTS['backup']['backupfile']}). Replacements: @v=firmware version from config, @d=devicename, @f=friendlyname1, @h=hostname from config, @H=device hostname (http source only), @F=configuration filename from MQTT request (mqtt source only), @t=topic")
    backup_file_formats = ['json', 'bin', 'dmp']
    backres.add_argument('-t', '--backup-type',
                         metavar='|'.join(backup_file_formats),
                         dest='backupfileformat',
                         choices=backup_file_formats,
                         default=DEFAULTS['backup']['backupfileformat'],
                         help=f"backup filetype (default: '{DEFAULTS['backup']['backupfileformat']}')")
    backres.add_argument('-E', '--extension',
                         dest='extension',
                         action='store_true',
                         default=DEFAULTS['backup']['extension'],
                         help=f"append filetype extension for -i and -o filename{' (default)' if DEFAULTS['backup']['extension'] else ''}")
    backres.add_argument('-e', '--no-extension',
                         dest='extension',
                         action='store_false',
                         default=DEFAULTS['backup']['extension'],
                         help=f"do not append filetype extension, use -i and -o filename as passed{' (default)' if not DEFAULTS['backup']['extension'] else ''}")
    backres.add_argument('-F', '--force-restore',
                         dest='forcerestore',
                         action='store_true',
                         default=DEFAULTS['backup']['forcerestore'],
                         help=f"force restore even configuration is identical{' (default)' if DEFAULTS['backup']['forcerestore'] else ''}")


    jsonformat = state.PARSER.add_argument_group('JSON output',
                                           'JSON format specification. To revert an option, insert "dont" or "no" after "json", e.g. --json-no-indent, --json-dont-show-pw, --json-no-header')
    jsonformat.add_argument('--json-indent',
                            metavar='<indent>',
                            dest='jsonindent',
                            type=int,
                            default=DEFAULTS['jsonformat']['indent'],
                            help=f"pretty-printed JSON output using indent level (default: '{DEFAULTS['jsonformat']['indent']}'). -1 disables indent.")
    jsonformat.add_argument('--json-no-indent', '--json-dont-indent', '--jsonno-indent', '--jsondont-indent', '--json-noindent', '--json-dontindent', '--jsonnoindent', '--jsondontindent',
                            dest='jsonindent',
                            action='store_const', const=-1,
                            help=configargparse.SUPPRESS)

    jsonformat.add_argument('--json-compact',
                            dest='jsoncompact',
                            action='store_true',
                            default=DEFAULTS['jsonformat']['compact'],
                            help=f"compact JSON output by eliminate whitespace{' (default)' if DEFAULTS['jsonformat']['compact'] else ''}")
    jsonformat.add_argument('--json-no-compact', '--json-dont-compact', '--jsonno-compact', '--jsondont-compact', '--json-nocompact', '--json-dontcompact', '--jsonnocompact', '--jsondontcompact',
                            dest='jsoncompact',
                            action='store_false',
                            help=configargparse.SUPPRESS)

    jsonformat.add_argument('--json-show-pw',
                            dest='jsonhidepw',
                            action='store_false',
                            default=DEFAULTS['jsonformat']['hidepw'],
                            help=f"unhide passwords{' (default)' if not DEFAULTS['jsonformat']['hidepw'] else ''}")
    jsonformat.add_argument('--json-no-show-pw', '--json-dont-show-pw', '--jsonno-show-pw', '--jsondont-show-pw', '--json-noshow-pw', '--json-dontshow-pw', '--jsonnoshow-pw', '--jsondontshow-pw',
                            dest='jsonhidepw',
                            action='store_true',
                            help=configargparse.SUPPRESS)
    jsonformat.add_argument('--json-header',
                            dest='jsonheader',
                            action='store_true',
                            default=DEFAULTS['jsonformat']['header'],
                            help=f"include the key 'header' (information about the program run and the config data) in the JSON output{' (default)' if DEFAULTS['jsonformat']['header'] else ''}")
    jsonformat.add_argument('--json-no-header', '--json-dont-header', '--jsonno-header', '--jsondont-header', '--json-noheader', '--json-dontheader', '--jsonnoheader', '--jsondontheader',
                            dest='jsonheader',
                            action='store_false',
                            help=configargparse.SUPPRESS)

    # for backward compatibility only
    jsonformat.add_argument('--json-hide-pw', dest='jsonhidepw', action='store_true', help=configargparse.SUPPRESS)
    jsonformat.add_argument('--json-unhide-pw', dest='jsonhidepw', action='store_false', help=configargparse.SUPPRESS)

    # for backward compatibility only
    jsonformat.add_argument('--json-sort', dest='jsonsort', action='store_true', default=DEFAULTS['jsonformat']['sort'], help=configargparse.SUPPRESS)
    jsonformat.add_argument('--json-unsort', '--json-no-sort', '--json-dont-sort', dest='jsonsort', action='store_false', help=configargparse.SUPPRESS)


    cmndformat = state.PARSER.add_argument_group('Tasmota command output',
                                           'Tasmota command output format specification. To revert an option, insert "dont" or "no" after "cmnd", e.g. --cmnd-no-indent, --cmnd-dont-sort')
    cmndformat.add_argument('--cmnd-indent',
                            metavar='<indent>',
                            dest='cmndindent',
                            type=int,
                            default=DEFAULTS['cmndformat']['indent'],
                            help=f"Tasmota command grouping indent level (default: '{DEFAULTS['cmndformat']['indent']}'). 0 disables indent")
    cmndformat.add_argument('--cmnd-no-indent', '--cmnd-dont-indent', '--cmndno-indent', '--cmnddont-indent', '--cmnd-noindent', '--cmnd-dontindent', '--cmndnoindent', '--cmnddontindent',
                            dest='cmndindent',
                            action='store_const', const=0,
                            help=configargparse.SUPPRESS)

    cmndformat.add_argument('--cmnd-groups',
                            dest='cmndgroup',
                            action='store_true',
                            default=DEFAULTS['cmndformat']['group'],
                            help=f"group Tasmota commands{' (default)' if DEFAULTS['cmndformat']['group'] else ''}")
    cmndformat.add_argument('--cmnd-no-groups', '--cmnd-dont-groups', '--cmndno-groups', '--cmnddont-groups', '--cmnd-nogroups', '--cmnd-dontgroups', '--cmndnogroups', '--cmnddontgroups',
                            dest='cmndgroup',
                            action='store_false',
                            help=configargparse.SUPPRESS)

    cmndformat.add_argument('--cmnd-sort',
                            dest='cmndsort',
                            action='store_true',
                            default=DEFAULTS['cmndformat']['sort'],
                            help=f"sort Tasmota commands{' (default)' if DEFAULTS['cmndformat']['sort'] else ''}")
    cmndformat.add_argument('--cmnd-no-sort', '--cmnd-dont-sort', '--cmndno-sort', '--cmnddont-sort', '--cmnd-nosort', '--cmnd-dontsort', '--cmndnosort', '--cmnddontsort', '--cmnd-unsort',
                            dest='cmndsort',
                            action='store_false',
                            help=configargparse.SUPPRESS)

    cmndformat.add_argument('--cmnd-use-rule-concat',
                            dest='cmnduseruleconcat',
                            action='store_true',
                            default=DEFAULTS['cmndformat']['useruleconcat'],
                            help=f"use rule concatenation with + for Tasmota 'Rule' command{' (default)' if DEFAULTS['cmndformat']['useruleconcat'] else ''}")
    cmndformat.add_argument('--cmnd-no-use-rule-concat', '--cmnd-donot-use-rule-concat', '--cmndno-use-rule-concat', '--cmnddonot-use-rule-concat', '--cmnd-nouse-rule-concat', '--cmnd-donotuse-rule-concat', '--cmndnouse-rule-concat', '--cmnddonotuse-rule-concat',
                            dest='cmnduseruleconcat',
                            action='store_false',
                            help=configargparse.SUPPRESS)

    cmndformat.add_argument('--cmnd-use-backlog',
                            dest='cmndusebacklog',
                            action='store_true',
                            default=DEFAULTS['cmndformat']['usebacklog'],
                            help=f"use 'Backlog' for Tasmota commands as much as possible{' (default)' if DEFAULTS['cmndformat']['usebacklog'] else ''}")
    cmndformat.add_argument('--cmnd-no-use-backlog', '--cmnd-donot-use-backlog', '--cmndno-use-backlog', '--cmnddonot-use-backlog', '--cmnd-nouse-backlog', '--cmnd-donotuse-backlog', '--cmndnouse-backlog', '--cmnddonotuse-backlog',
                            dest='cmndusebacklog',
                            action='store_false',
                            help=configargparse.SUPPRESS)


    common = state.PARSER.add_argument_group('Common', 'Optional arguments')
    common.add_argument('-c', '--config',
                        metavar='<configfile>',
                        dest='configfile',
                        default=DEFAULTS['common']['configfile'],
                        is_config_file=True,
                        help=f"program config file - can be used to set default command parameters (default: {DEFAULTS['common']['configfile']})")

    common.add_argument('-S', '--output',
                        dest='output',
                        action='store_true',
                        default=DEFAULTS['common']['output'],
                        help=f"display output regardsless of backup/restore usage{' (default)' if DEFAULTS['common']['output'] else ' (default do not output on backup or restore usage)'}")
    output_formats = ['json', 'cmnd', 'command']
    common.add_argument('-T', '--output-format',
                        metavar='|'.join(output_formats),
                        dest='outputformat',
                        choices=output_formats,
                        default=DEFAULTS['common']['outputformat'],
                        help=f"display output format (default: '{DEFAULTS['common']['outputformat']}')")
    groups = get_grouplist(SETTINGS[0][2])
    if VIRTUAL in groups:
        groups.remove(VIRTUAL)
    groups.append('Settings')
    groups.sort()
    common.add_argument('-g', '--group',
                        dest='filter',
                        metavar='<groupname>',
                        choices=groups,
                        nargs='+',
                        type=lambda s: s.title(),
                        default=DEFAULTS['common']['filter'],
                        help=f"limit data processing to command groups {groups} (default {'no filter' if DEFAULTS['common']['filter'] is None else DEFAULTS['common']['filter']})")
    common.add_argument('-w', '--ignore-warnings',
                        dest='ignorewarning',
                        action='store_true',
                        default=DEFAULTS['common']['ignorewarning'],
                        help=f"do not exit on warnings{' (default)' if DEFAULTS['common']['ignorewarning'] else ''}. Not recommended, used by your own responsibility!")
    common.add_argument('--dry-run',
                        dest='dryrun',
                        action='store_true',
                        default=DEFAULTS['common']['dryrun'],
                        help=f"test program without changing configuration data on device or file{' (default)' if DEFAULTS['common']['dryrun'] else ''}")


    info = state.PARSER.add_argument_group('Info', 'Extra information')
    info.add_argument('--debug',
                      dest='debug',
                      action='store_true',
                      help=configargparse.SUPPRESS)
    info.add_argument('-h', '--help',
                      dest='shorthelp',
                      action='store_true',
                      help='show usage help message and exit')
    info.add_argument("-H", "--full-help",
                      action="help",
                      help="show full help message and exit")
    info.add_argument('-v', '--verbose',
                      dest='verbose',
                      action='store_true',
                      help='produce more output about what the program does')
    info.add_argument('-V', '--version',
                      dest='version',
                      action='count',
                      help="show program version (and config version if --source is given) and exit")

    _args = state.PARSER.parse_args()

    if _args.version is not None:
        print(PROG)
        if _args.debug:
            print()
            print(f"Script:   {os.path.basename(__file__)}")
            print(f"Version:  {METADATA['VERSION_BUILD']}")
            print(f"Python:   {platform.python_version()}")
            print(f"Platform: {platform.platform()} - {platform.machine()}")
            print(f"OS:       {platform.system()} {platform.release()} {platform.version()}")
            print(f"Time:     {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        # sys.exit(ExitCode.OK)

    return _args

def main():
    """
    Program main: parse arguments, load the Tasmota configuration from the given source,
    decode it and do backup/restore/output
    """

    state.ARGS = parseargs()
    if state.ARGS.shorthelp:
        shorthelp()

    if not MQTT_MODULE:
        state.ARGS.mqttsource = None

    # check for ambiguous source parameters
    if sum(map(lambda i: i is not None, (state.ARGS.source, state.ARGS.httpsource, state.ARGS.mqttsource, state.ARGS.filesource))) > 1:
        log(ExitCode.ARGUMENT_ERROR, "I am confused! Several sources were given by -s, -d or -f parameter. Limit source to a single one", line=lineno())

    # default no configuration available
    state.CONFIG['encode'] = None

    if state.ARGS.debug:
        # Check whole setting definition
        check_setting_definition()

    # set the source type based on the criteria
    if state.ARGS.source is not None:
        # check source args
        url_parts = urllib.parse.urlparse(urllib.parse.quote(state.ARGS.source, safe='/:@'))
        # http(s)
        #   ARGS.source = http(s)://<user>:<password>@tasmota:<port>
        if url_parts.scheme in ('http', 'https'):
            state.ARGS.httpsource = state.ARGS.source

        # mqtt(s)
        #   ARGS.source = mqtt(s)://<user>:<password>@tasmota:<port>
        elif MQTT_MODULE and url_parts.scheme in ('mqtt', 'mqtts'):
            state.ARGS.mqttsource = state.ARGS.source

        # file:
        #   ARGS.source = file:// or (not http(s)and not mqtt(s) and <source> exists)
        elif url_parts.scheme in ('file',) or (
            state.ARGS.httpsource is None and
            state.ARGS.mqttsource is None and
            os.path.isfile(state.ARGS.source) and
            get_filetype(state.ARGS.source) == FileType.DMP
            ):
            state.ARGS.filesource = state.ARGS.source
        else:
            state.ARGS.httpsource = state.ARGS.source

    sources = sum(map(lambda i: i is not None, (state.ARGS.source, state.ARGS.httpsource, state.ARGS.mqttsource, state.ARGS.filesource)))
    if 0 == sources and state.ARGS.version is None:
        shorthelp()

    # souce is a file: pull config from Tasmota file
    if state.ARGS.filesource is not None:
        state.CONFIG['encode'] = load_tasmotaconfig(state.ARGS.filesource)

    # source is httpsource: load config from Tasmota http webserver
    if state.ARGS.httpsource is not None:
        state.CONFIG['encode'] = pull_http()

    # source is mqttsource: load config from Tasmota by MQTT request
    if state.ARGS.mqttsource is not None:
        state.CONFIG['encode'] = pull_mqtt()

    if sources > 0:
        if state.CONFIG['encode'] is None:
            # no config source given
            shorthelp(False)
            print()
            print(state.PARSER.epilog)
            sys.exit(ExitCode.OK)

        if len(state.CONFIG['encode']) == 0:
            source_label = 'Device ' if state.ARGS.httpsource is not None else 'Data ' if state.ARGS.mqttsource is not None else 'File '
            source_name = state.ARGS.httpsource if state.ARGS.httpsource is not None else state.ARGS.mqttsource if state.ARGS.mqttsource is not None else state.ARGS.filesource
            log(ExitCode.FILE_READ_ERROR,
                f"Unable to read configuration data from {source_label}'{source_name}'",
                line=lineno())

        # decrypt Tasmota config
        if config_has_settings_header(state.CONFIG['encode']):
            # config contains USE_UFILESYS tar header and trailing files
            state.CONFIG['header'] = state.CONFIG['encode'][0:16]
            state.CONFIG['decode'] = decrypt_encrypt(state.CONFIG['encode'][16:], has_header=True)
            # check length with given header info
            if len(state.CONFIG['decode']) > config_settings_size(state.CONFIG):
                # may be processed
                log(ExitCode.DATA_SIZE_MISMATCH, f"Number of bytes read does not match with header information - read {len(state.CONFIG['decode'])}, expected {config_settings_size(state.CONFIG)} byte", type_=LogType.WARNING, line=lineno())
            elif len(state.CONFIG['decode']) < config_settings_size(state.CONFIG):
                # less number of bytes can not be processed
                log(ExitCode.DATA_SIZE_MISMATCH, f"Number of bytes read does not match with header information, to small to process - read {len(state.CONFIG['decode'])}, expected {config_settings_size(state.CONFIG)} byte", line=lineno())
        else:
            # legacy config
            state.CONFIG['header'] = None
            state.CONFIG['decode'] = decrypt_encrypt(state.CONFIG['encode'], has_header=False)

        # config dict
        state.CONFIG['info'] = get_config_info(state.CONFIG['decode'])

    # check version compatibility
    if 'info' in state.CONFIG:
        if state.CONFIG['info']['version'] is not None:
            if state.ARGS.verbose or state.ARGS.version is not None:
                source_label = 'Device ' if state.ARGS.httpsource is not None else 'Data ' if state.ARGS.mqttsource is not None else 'File '
                source_name = state.ARGS.httpsource if state.ARGS.httpsource is not None else state.ARGS.mqttsource if state.ARGS.mqttsource is not None else state.ARGS.filesource
                log(msg=f"{source_label}'{source_name}' is using Tasmota v{get_versionstr(state.CONFIG['info']['version'])} on {HARDWARE.str(state.CONFIG['info']['hardware'])}",
                    type_=LogType.INFO if state.ARGS.version is None else None)
            supported_version = sorted(SETTINGS, key=lambda s: s[0], reverse=True)[0][0]
            if state.CONFIG['info']['version'] > supported_version and not state.ARGS.ignorewarning:
                try:
                    columns = os.get_terminal_size()[0]
                except OSError:
                    columns = 80
                log(ExitCode.UNSUPPORTED_VERSION, \
                    "\n           ".join(textwrap.wrap(\
                    "Tasmota configuration data v{} currently unsupported! "
                    "The read configuration data is newer than the last supported v{} by this program. "
                    "Newer Tasmota versions may contain changed data structures so that the data with "
                    "older versions may become incompatible. You can force proceeding at your own risk "
                    "by appending the parameter '--ignore-warnings'. "
                    "Be warned: Forcing can lead to unpredictable results for your Tasmota device. "
                    "In the worst case, your Tasmota device  will not respond and you will have to flash "
                    "it again using the serial interface. If you are unsure and do not know the  changes "
                    "in the configuration structure, you may able to use the developer version of this "
                    "program from https://github.com/tasmota/decode-config/tree/development.", \
                    columns - 16)) \
                    .format(get_versionstr(state.CONFIG['info']['version']), get_versionstr(supported_version)),
                    type_=LogType.WARNING)

    if state.ARGS.version is None:
        # decode into mapping dictionary
        # first we need full mapped data for function macros in 2. step
        state.CONFIG['valuemapping'] = bin2mapping(state.CONFIG, raw=True)
        # second decode data using function macros
        state.CONFIG['groupmapping'] = bin2mapping(state.CONFIG, raw=False)

    if state.ARGS.version is not None:
        sys.exit(ExitCode.OK)

    if state.ARGS.backupfile is not None:
        # backup to file(s)
        for backupfile in state.ARGS.backupfile:
            backup(backupfile, state.ARGS.backupfileformat, state.CONFIG)

    if state.ARGS.restorefile is not None:
        # restore from file
        restore(state.ARGS.restorefile, state.ARGS.backupfileformat, state.CONFIG)

    if (state.ARGS.backupfile is None and state.ARGS.restorefile is None) or state.ARGS.output:
        if state.ARGS.outputformat == 'json':
            # json screen output
            print(get_jsonstr(state.CONFIG['groupmapping'], state.ARGS.jsonsort, state.ARGS.jsonindent, state.ARGS.jsoncompact, state.ARGS.jsonheader))

        if state.ARGS.outputformat in ('cmnd', 'command'):
            # Tasmota command output
            output_tasmotacmnds(mapping2cmnd(state.CONFIG))

    if state.EXIT_CODE not in (ExitCode.OK, ExitCode.RESTORE_SKIPPED) and state.ARGS.ignorewarning:
        # ignored warnings are no error - but 'restore skipped' is no warning and still returned
        state.EXIT_CODE = ExitCode.OK
    sys.exit(state.EXIT_CODE)

if __name__ == "__main__":
    main()
