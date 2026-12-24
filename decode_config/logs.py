"""Diagnostic output of a decode-config run."""

import sys
from enum import StrEnum


class LogType(StrEnum):
    """Message severity of a log entry."""

    INFO = "INFO"
    WARNING = "WARNING"


def log(msg: str, type_: LogType = LogType.INFO) -> None:
    """

    Write a message to stderr.

    """
    prefix = "" if type_ is LogType.INFO else f"{type_}: "
    print(f"{prefix}{msg}", file=sys.stderr)
