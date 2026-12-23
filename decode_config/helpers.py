"""Small value encoding and evaluation helpers."""

import math
import struct
from decode_config.constants import EVAL_BUILTINS, HIDDEN_PASSWORD
from decode_config import state
# ----------------------------------------------------------------------
# Settings helper
# ----------------------------------------------------------------------
def float32read(value):
    """
    Float32 read helper: shortest float representation which survives the conversion back to float32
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

def passwordread(value):
    """
    Password read helper
    """
    return HIDDEN_PASSWORD if state.ARGS.jsonhidepw else value

def passwordwrite(value):
    """
    Password write helper
    """
    return None if value == HIDDEN_PASSWORD else value

def safe_eval(expression, scope):
    """
    eval() with restricted builtins.
    Note: this is no real sandbox, it only prevents access to dangerous builtins.
    Expressions must still come from trusted sources (the settings table), never from user input.

    @param expression:
        python expression string
    @param scope:
        dict with the names available within the expression

    @return:
        result of the expression
    """
    scope = dict(scope)
    scope['__builtins__'] = EVAL_BUILTINS
    return eval(expression, scope)     # pylint: disable=eval-used

def pick_fields(fields, namespace):
    """
    Pick the variables named in the comma separated string <fields> from <namespace>

    @return:
        value for a single name, tuple of values for several names
    """
    names = [name.strip() for name in fields.split(',')]
    if len(names) == 1:
        return namespace[names[0]]
    return tuple(namespace[name] for name in names)
