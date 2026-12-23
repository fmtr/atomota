"""Diagnostic output and exit-code bookkeeping."""

import os.path
import sys
from decode_config.errors import ExitCode
from decode_config import state
# ======================================================================
# Common helper
# ======================================================================
class LogType:
    """
    Logging types
    """
    INFO = 'INFO'
    WARNING = 'WARNING'
    ERROR = 'ERROR'

def lineno():
    """
    Get the line number of the caller - used for the line argument of log()

    @return:
        source line number of the call of lineno()
    """
    return sys._getframe(1).f_lineno    # pylint: disable=protected-access

def log(status=0, msg="end", type_=LogType.ERROR, src=None, doexit=None, line=None):
    """
    Called when the program should be exit

    @param status:
        the exit status program returns to callert
    @param msg:
        the msg logged before exit
    @param type_:
        msg type: 'INFO', 'WARNING' or 'ERROR'
    @param doexit:
        True to exit program, otherwise return
    """

    def message(msg, type_=None, status=None, line=None):
        """
        Writes a message to stdout

        @param msg:
            message to output
        @param type_:
            INFO, WARNING or ERROR
        @param status:
            status number
        """
        sdelimiter = ' ' if status is not None and type_ is not None and status > 0 else ''
        styp = type_ if type_ is not None else ''
        sdelimiter2 = sdelimiter if line is not None else ''
        sstatus = status if status is not None and status > 0 else ''
        scolon = ': ' if type_ is not None or line is not None else ''
        slineno = f'(@{line:04d})' if line is not None else ''
        print(f'{styp}{sdelimiter}{sstatus}{sdelimiter2}{slineno}{scolon}{msg}', file=sys.stderr)

    if src is not None:
        msg = f'{src} ({msg})'
    message(msg, type_=type_ if status != ExitCode.OK else LogType.INFO if state.ARGS.version is None else None, status=status, line=line)
    if status:
        # keep the last error/warning/restore skipped status - plain messages (status 0 or None) must not reset it
        state.EXIT_CODE = status
    if LogType.INFO == type_ and doexit is None:
        doexit = False
    if LogType.WARNING == type_:
        doexit = not state.ARGS.ignorewarning
    if LogType.ERROR == type_ and doexit is None:
        doexit = True
    if doexit:
        log(msg=f"Premature exit - #{status} {ExitCode.str(status)}", type_=None, status=None, line=None)
        sys.exit(status)    # not EXIT_CODE: the log() call above has reset it to None (status=None)

def shorthelp(doexit=True):
    """
    Show short help (usage) only - ued by own -h handling

    @param doexit:
        sys.exit with OK if True
    """
    print(state.PARSER.description)
    print()
    state.PARSER.print_usage()
    print()
    prog = os.path.basename(sys.argv[0])
    print(f"For advanced help use '{prog} -H' or '{prog} --full-help'")
    print()
    if doexit:
        sys.exit(ExitCode.OK)
