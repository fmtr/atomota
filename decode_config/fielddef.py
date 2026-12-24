"""Settings field definition parsing and validation."""

import copy
import re
import struct
import sys

from decode_config import state
from decode_config.constants import SETTING_OBJECTS
from decode_config.errors import ExitCode
from decode_config.hardware import HARDWARE
from decode_config.helpers import safe_eval
from decode_config.logs import lineno, log
from decode_config.models import FieldData, FieldDef


def bitsread(value, pos=0, bits=1):
    """
    Reads bit(s) of a number

    @param value:
        the number from which to read

    @param pos:
        which bit position to read

    @param bits:
        how many bits to read (1 if omitted)

    @return:
        the bit value(s)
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
        value &= (1<<bits)-1
    return value

def exec_function(func_, value, idx=None):
    """
    Execute an evaluable string or callable function using macros

    @param func_:
        a callable function or evaluable string
    @param value:
        original value
    @param idx:
        possible array index

    @return:
        (un)converted value
    """
    try:
        if isinstance(func_, str):
            # evaluate strings
            if idx is None:
                idx = ''
            elif len(idx) == 1:
                idx = idx[0]
            valuemapping = copy.deepcopy(state.CONFIG['valuemapping'])    # pylint: disable=possibly-unused-variable
            func_ = func_.replace('@', 'valuemapping')
            func_ = func_.replace('$', 'value')
            func_ = func_.replace('#', 'idx')
            scope = locals()
            scope.update(SETTING_OBJECTS)
            scope.update({"ARGS": state.ARGS})
            value = safe_eval(func_, scope)

        elif callable(func_):
            # use as format function
            if isinstance(idx, int):
                value = func_(value, idx)
            else:
                value = func_(value)

    except Exception as err:    # pylint: disable=broad-except
        # intentionally broad: converter code from the settings table may raise any exception on invalid values
        log(ExitCode.INTERNAL_ERROR, f'{err}', line=lineno())

    return value

def validate_value(value, fielddef: FieldDef) -> bool:
    """
    Check a value against the validator expression of a field definition
    """
    if value == 0:
        # can not complete all validate condition
        # some Tasmota values are not allowed to be 0 on input
        # even though these values are set to 0 on Tasmota initial.
        # so we can't validate 0 values
        return True

    if fielddef.data.validator is None:
        return True

    try:
        return safe_eval(fielddef.data.validator.replace('$', 'value'), {'value': value, 'HARDWARE': HARDWARE})
    except Exception:     # pylint: disable=broad-except
        # intentionally broad: any failure of the validate expression means "value is not valid"
        return False

def get_formatcount(format_):
    """
    Get format prefix count

    @param format_:
        format specifier

    @return:
        prefix count or 1 if not specified
    """
    if isinstance(format_, str):
        match = re.search(r'\s*(\d+)', format_)
        if match:
            return int(match.group(0))

    return 1

def get_formattype(format_):
    """
    Get format type and bitsize without prefix

    @param format_:
        format specifier

    @return:
        (format_, 0) or (format without prefix, bitsize)
    """
    formattype = format_
    bitsize = 0
    if isinstance(format_, str):
        match = re.search(r'\s*(\D+)', format_)
        if match:
            formattype = match.group(0)
            bitsize = struct.calcsize(formattype) * 8
    return formattype, bitsize

def get_fieldminmax(fielddef: FieldDef) -> tuple[int, int]:
    """
    Minimum and maximum value the format of a field can hold
    """
    # pylint: disable=bad-whitespace
    minmax = {'c': (0,                   0xff),
              '?': (0,                   1),
              'b': (~0x7f,               0x7f),
              'B': (0,                   0xff),
              'h': (~0x7fff,             0x7fff),
              'H': (0,                   0xffff),
              'i': (~0x7fffffff,         0x7fffffff),
              'I': (0,                   0xffffffff),
              'l': (~0x7fffffff,         0x7fffffff),
              'L': (0,                   0xffffffff),
              'q': (~0x7fffffffffffffff, 0x7fffffffffffffff),
              'Q': (0,                   0x7fffffffffffffff),
              'f': (sys.float_info.min,  sys.float_info.max),
              'd': (sys.float_info.min,  sys.float_info.max),
             }
    # pylint: enable=bad-whitespace
    format_ = fielddef.format
    min_ = 0
    max_ = 0

    minmax_format = minmax.get(format_[-1:], None)
    if minmax_format is not None:
        min_, max_ = minmax_format
        max_ *= get_formatcount(format_)
    elif format_[-1:].lower() in ['s', 'p']:
        # s and p may have a prefix as length
        max_ = get_formatcount(format_)

    return min_, max_

def get_fieldlength(fielddef: FieldDef) -> int:
    """
    Length in bytes of a field, including all elements of an array field
    """
    array = fielddef.data.array

    # an array sums the length of all of its elements
    if array:
        return sum(get_fieldlength(get_subfielddef(fielddef)) for _ in range(array[0]))

    # a group sums the length of its members, counting each address once
    if isinstance(fielddef.format, dict):
        length = 0
        base = None
        for member in fielddef.format.values():
            if base != member.address.base:
                base = member.address.base
                length += get_fieldlength(member)
        return length

    return struct.calcsize(fielddef.format)


def get_subfielddef(fielddef: FieldDef) -> FieldDef:
    """
    Definition of a single element of an array field
    """
    array = fielddef.data.array

    return fielddef.model_copy(update={"data": FieldData(
        array=array[1:] if len(array) > 1 else None,
        validator=fielddef.data.validator,
        command=fielddef.data.command,
    )})
