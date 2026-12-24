"""Field value converters for scripts and rules."""

import struct

from decode_config import state
from decode_config.constants import HIDDEN_PASSWORD, STR_CODING, UNISHOX_ERRORS
from decode_config.errors import ConfigError, ExitCode
from decode_config.fielddef import exec_function, get_fieldlength, get_subfielddef
from decode_config.helpers import passwordread, passwordwrite
from decode_config.logs import LogType, log
from decode_config.models import FieldDef
from decode_config.unishox import Unishox

RULES_SIZE = 512
SCRIPT_SIZE = 3072


def scriptread(value: str) -> str | bool:
    """

    Script text of a settings value, False when scripting is not used.

    """

    if not scripting_used():
        return False

    if not scripting_compressed():
        return value

    uncompressed = unishox_decompress(bytes.fromhex(value))
    return value if uncompressed is None else uncompressed


def scriptwrite(value: str | bytes) -> bytes | bool:
    """

    Settings value holding the script text, False when scripting is not used.

    """

    if not scripting_used():
        return False

    if not scripting_compressed():
        return value

    fielddef = state.CONFIG['info'].template.get('script')
    if fielddef is None:
        raise ConfigError(ExitCode.INTERNAL_ERROR, "the settings template has no 'script' definition")

    return unishox_compress(value, get_fieldlength(fielddef))


def isscript(value: str) -> str | bool:
    """

    Value of a rule setting, False while the rule space is used by a script.

    """

    if scripting_used():
        return value

    return False


def rulesread(value: str) -> str | bool:
    """

    Rule text of a settings value, False while the rule space is used by a script.

    """

    if scripting_used():
        return False

    # a stored rule starts with a NUL byte and the uncompressed size when it is compressed
    if len(value) > 2 and value[0] == '\x00':
        uncompressed = unishox_decompress(bytes.fromhex(value[3:]))
        return value if uncompressed is None else uncompressed

    return value


def ruleswrite(value: str | bytes) -> bytes | str | bool:
    """

    Settings value holding the rule text, False while the rule space is used by a script.

    A rule is stored uncompressed while `SetOption93` is off. With it on, an empty rule is two NUL
    bytes and a rule at least the size of its field is stored compressed: a NUL byte, the
    uncompressed size in 8 byte blocks, then the compressed text.

    """

    if scripting_used():
        return False

    length = rules_fieldlength()
    if should_compress_rules(value, length):
        try:
            compressed = unishox_compress(value, length)
        except UNISHOX_ERRORS:
            return value
        return b'\x00' + struct.pack("B", (len(value) + 7) // 8) + compressed

    if len(value) == 0:
        return b'\x00\x00'

    return value


def scripting_used() -> bool:
    """

    Whether the settings data uses the scripting space.

    """

    return state.CONFIG['valuemapping'].get('scripting_used', 0) == 1


def scripting_compressed() -> bool:
    """

    Whether the scripting space holds Unishox compressed text.

    """

    return state.CONFIG['valuemapping'].get('scripting_compressed', 0) == 1


def rules_fieldlength() -> int:
    """

    Size of one rule field, the Tasmota default when the template does not define it.

    """

    fielddef = state.CONFIG['info'].template.get('rules')
    if fielddef is None:
        raise ConfigError(ExitCode.INTERNAL_ERROR, "the settings template has no 'rules' definition")

    try:
        return get_fieldlength(get_subfielddef(fielddef))
    except (IndexError, KeyError, TypeError, ValueError):
        return RULES_SIZE


def should_compress_rules(value: str | bytes, length: int) -> bool:
    """

    Whether a rule text has to be stored compressed for this platform and size.

    """

    flag4 = state.CONFIG['info'].template.get('flag4')
    if flag4 is None or 'compress_rules_cpu' not in flag4.format:
        return False

    return len(value) > 0 and value[0] != '\x00' and len(value) >= length


def unishox_decompress(compressed: bytes) -> str | None:
    """

    Text of a Unishox compressed setting, None when it cannot be decompressed.

    """

    uncompressed = bytearray(SCRIPT_SIZE)
    try:
        Unishox().decompress(compressed, len(compressed), uncompressed, len(uncompressed))
    except UNISHOX_ERRORS:
        return None

    return decoded_text(uncompressed)


def decoded_text(uncompressed: bytearray) -> str:
    """

    Text up to the first NUL byte of a decompressed setting.

    """

    try:
        return str(uncompressed, STR_CODING).split('\x00')[0]
    except UnicodeDecodeError as err:
        log(msg=f"Compressed string - {err}:\n                   {err.args[1]}", type_=LogType.WARNING)
        return str(uncompressed, STR_CODING, 'backslashreplace').split('\x00')[0]


def unishox_compress(value: str | bytes, size: int) -> bytes:
    """

    Unishox compression of a setting value into `size` bytes.

    """

    text = bytes(value, STR_CODING) if isinstance(value, str) else value
    compressed = bytearray(size)
    Unishox().compress(text, len(text), compressed, len(compressed))

    end = compressed.find(b'\x00')
    return compressed[:end] if end >= 0 else compressed


def read_converter(value: object, fielddef: FieldDef, raw: bool = False) -> object:
    """

    Field value with its read converter applied, unchanged when reading raw values.

    """

    readconverter = fielddef.converter.read

    # passwords are always converted, their raw value must not reach the output
    if readconverter is passwordread:
        raw = False

    if raw or readconverter is None:
        return value

    if readconverter is False:
        return False

    return exec_function(readconverter, value)


def write_converter(value: object, fielddef: FieldDef, raw: bool = False) -> object:
    """

    Field value with its write converter applied.

    """

    writeconverter = fielddef.converter.write

    if writeconverter is passwordwrite:
        raw = False

    if raw or writeconverter is None:
        return value

    return exec_function(writeconverter, value)


def cmnd_converter(value: object, idx: int | list[int], fielddef: FieldDef) -> object:
    """

    Tasmota command or commands setting a value, None when the value cannot be sent.

    """

    readconverter = fielddef.converter.read
    writeconverter = fielddef.converter.write
    hidden = readconverter is passwordread or writeconverter is passwordwrite
    if hidden and value == HIDDEN_PASSWORD:
        return None

    result = value if hidden else None

    tasmotacmnd = fielddef.data.command.tasmota if fielddef.data.command else None
    if isinstance(tasmotacmnd, list):
        return [exec_function(cmnd, value, idx) for cmnd in tasmotacmnd]

    if tasmotacmnd:
        return exec_function(tasmotacmnd, value, idx)

    return result
