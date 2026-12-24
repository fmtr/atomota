"""Settings field definition parsing and validation."""

import copy
import re
import struct
import sys

from decode_config import state
from decode_config.constants import SETTING_OBJECTS
from decode_config.errors import ConfigError, ExitCode
from decode_config.hardware import HARDWARE
from decode_config.helpers import safe_eval
from decode_config.models import Converter, FieldData, FieldDef

MINMAX = {
    'c': (0, 0xff),
    '?': (0, 1),
    'b': (~0x7f, 0x7f),
    'B': (0, 0xff),
    'h': (~0x7fff, 0x7fff),
    'H': (0, 0xffff),
    'i': (~0x7fffffff, 0x7fffffff),
    'I': (0, 0xffffffff),
    'l': (~0x7fffffff, 0x7fffffff),
    'L': (0, 0xffffffff),
    'q': (~0x7fffffffffffffff, 0x7fffffffffffffff),
    'Q': (0, 0x7fffffffffffffff),
    'f': (sys.float_info.min, sys.float_info.max),
    'd': (sys.float_info.min, sys.float_info.max),
}


def bitsread(value: int | str | float, pos: int | str = 0, bits: int = 1) -> int:
    """

    Bits of a number, read from a bit position and masked to the given width.

    """

    if isinstance(value, str):
        value = int(value, 0)
    if isinstance(value, float):
        value = int(value)
    if isinstance(pos, str):
        pos = int(pos, 0)

    if pos >= 0:
        value >>= pos
    else:
        value <<= abs(pos)

    if bits > 0:
        value &= (1 << bits) - 1

    return value


def exec_function(func: Converter, value: object, idx: int | list[int] | None = None) -> object:
    """

    Value converted by a callable or an evaluable expression of a settings definition.

    """

    try:
        if callable(func):
            if isinstance(idx, int):
                return func(value, idx)
            return func(value)

        if isinstance(func, str):
            return evaluate(func, value, idx)
    except Exception as err:
        # intentionally broad: converter code from the settings table may raise any exception on invalid values
        raise ConfigError(ExitCode.INTERNAL_ERROR, f"{err}") from err

    return value


def evaluate(expression: str, value: object, idx: int | list[int] | None) -> object:
    """

    Expression of a settings definition evaluated against the value and the decoded data.

    `@` reads the decoded value mapping, `$` the value itself and `#` the array index.

    """

    if idx is None:
        idx = ''
    elif len(idx) == 1:
        idx = idx[0]

    expression = expression.replace('@', 'valuemapping').replace('$', 'value').replace('#', 'idx')

    # the names below are the variables the substituted expression reads
    valuemapping = copy.deepcopy(state.CONFIG['valuemapping'])
    scope = locals()
    scope.update(SETTING_OBJECTS)

    return safe_eval(expression, scope)


def validate_value(value: object, fielddef: FieldDef) -> bool:
    """

    Whether a value satisfies the validator expression of a field definition.

    """

    if value == 0:
        # Tasmota rejects some values as input that it stores itself as 0, so 0 cannot be validated
        return True

    if fielddef.data.validator is None:
        return True

    try:
        return safe_eval(fielddef.data.validator.replace('$', 'value'), {'value': value, 'HARDWARE': HARDWARE})
    except Exception:
        # intentionally broad: any failure of the expression means the value is not valid
        return False


def get_formatcount(format_: str | dict[str, FieldDef]) -> int:
    """

    Element count prefix of a struct format, 1 when it has none.

    """

    if isinstance(format_, str):
        match = re.search(r'\s*(\d+)', format_)
        if match:
            return int(match.group(0))

    return 1


def get_formattype(format_: str | dict[str, FieldDef]) -> tuple[str, int]:
    """

    Type character of a struct format without its count prefix, and its size in bits.

    """

    if isinstance(format_, str):
        match = re.search(r'\s*(\D+)', format_)
        if match:
            return match.group(0), struct.calcsize(match.group(0)) * 8

    return format_, 0


def get_fieldminmax(fielddef: FieldDef) -> tuple[int, int]:
    """

    Smallest and largest value the format of a field can hold.

    """

    format_ = fielddef.format
    minmax_format = MINMAX.get(format_[-1:])
    if minmax_format is not None:
        min_, max_ = minmax_format
        return min_, max_ * get_formatcount(format_)

    if format_[-1:].lower() in ('s', 'p'):
        return 0, get_formatcount(format_)

    return 0, 0


def get_fieldlength(fielddef: FieldDef) -> int:
    """

    Length in bytes of a field, all elements of an array field included.

    """

    array = fielddef.data.array
    if array:
        return sum(get_fieldlength(get_subfielddef(fielddef)) for _ in range(array[0]))

    if isinstance(fielddef.format, dict):
        return group_length(fielddef.format)

    return struct.calcsize(fielddef.format)


def group_length(members: dict[str, FieldDef]) -> int:
    """

    Length in bytes of a group field, counting each address once.

    """

    length = 0
    base = None
    for member in members.values():
        if base != member.address.base:
            base = member.address.base
            length += get_fieldlength(member)

    return length


def get_subfielddef(fielddef: FieldDef) -> FieldDef:
    """

    Definition of a single element of an array field.

    """

    array = fielddef.data.array
    element = FieldData(
        array=array[1:] if len(array) > 1 else None,
        validator=fielddef.data.validator,
        command=fielddef.data.command,
    )
    return fielddef.model_copy(update={"data": element})
