"""Small value encoding and evaluation helpers."""

import math
import struct

from decode_config import state
from decode_config.constants import EVAL_BUILTINS, HIDDEN_PASSWORD


def float32read(value: float | int) -> float | int:
    """

    Shortest representation of a value that survives a conversion back to float32.

    """
    try:
        raw = struct.pack('<f', value)
        if math.isfinite(value):
            for precision in range(1, 10):
                short = float(f"{value:.{precision}g}")
                if struct.pack('<f', short) == raw:
                    return short
    except (struct.error, OverflowError, TypeError):
        pass

    return value


def passwordread(value: str) -> str:
    """

    Replace a password of the decoded data when the jsonhidepw option is set.

    """
    return HIDDEN_PASSWORD if state.OPTIONS.jsonhidepw else value


def passwordwrite(value: str) -> str | None:
    """

    Discard a hidden password so that it is not written back to the device.

    """
    return None if value == HIDDEN_PASSWORD else value


def safe_eval(expression: str, scope: dict[str, object]) -> object:
    """

    Evaluate an expression of the settings table with restricted builtins.

    This is no real sandbox, it only removes access to the dangerous builtins. The
    expression must still come from a trusted source and never from user input.

    """
    scope = dict(scope)
    scope['__builtins__'] = EVAL_BUILTINS
    return eval(expression, scope)     # pylint: disable=eval-used
