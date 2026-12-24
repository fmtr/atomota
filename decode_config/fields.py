"""Reading and writing individual settings fields."""

import copy
import itertools
import struct

from decode_config import state
from decode_config.constants import SETTINGVAR, STR_CODING, VIRTUAL
from decode_config.converters import SCRIPT_SIZE, cmnd_converter, decoded_text, read_converter, write_converter
from decode_config.fielddef import bitsread, get_fieldlength, get_fieldminmax, get_formatcount, get_formattype, get_subfielddef, validate_value
from decode_config.hardware import HARDWARE
from decode_config.logs import LogType, log
from decode_config.models import FieldDef
from decode_config.unishox import Unishox


def is_filtergroup(group: str | None) -> bool:
    """

    Whether a setting group passes the group filter of the current options.

    """

    if state.OPTIONS.filter is None:
        return True

    if group is None:
        return False

    if group == VIRTUAL:
        return True

    groups = [groupname.title() for groupname in state.OPTIONS.filter]
    return group.title() in groups

def get_fieldvalue(fieldname: str, fielddef: FieldDef, dobj: bytes | bytearray, addr: int, idxoffset: int = 0) -> object:
    """

    Value of a single field read from the settings data.

    """

    hardware = fielddef.hardware
    format_ = fielddef.format
    bits = fielddef.address.bits
    bitshift = fielddef.address.bitshift
    strindex = fielddef.strindex

    value_ = 0
    unpackedvalue = struct.unpack_from(format_, dobj, addr)
    _, bitsize = get_formattype(format_)

    if format_[-1:] in ['f', 'd']:
        # floating point values must not be handled as integer
        value_ = unpackedvalue[0]
    elif format_[-1:].lower() not in ['s', 'p']:
        for val in unpackedvalue:
            value_ <<= bitsize
            value_ = value_ + val
        value_ = bitsread(value_, bitshift, bits)
    else:
        value_ = ""

        # max length of this field
        maxlength = get_fieldlength(fielddef)

        # pay attention of compressed strings
        compressed_str = False
        try:
            if fieldname == 'rules' and \
               unpackedvalue[0][0] == 0 and \
               unpackedvalue[0][1] != 0 and \
               'compress_rules_cpu' in state.CONFIG['info'].template['flag4'].format:
                compressed_str = True
            if fieldname == 'script' and \
               'scripting_compressed' in state.CONFIG['info'].template and \
               state.CONFIG['valuemapping'].get('scripting_compressed', 0) == 1:
                compressed_str = True
        except (IndexError, KeyError):
            pass

        if compressed_str:
            # can't use encode()/decode() 'cause this will result in loosing valuecontent - use hex string instead
            if fieldname == 'rules':
                data = unpackedvalue[0][1:]
                # compressed strings (rule) may contain trailing garbadge from uncompressed string after first \x00
                str_ = data[:data.find(0)].hex()
            elif fieldname == 'script':
                data = unpackedvalue[0]
                # compressed strings (rule) may contain trailing garbadge from uncompressed string after first \x00
                str_ = data[:data.find(0)].hex()
            sarray = None
        else:
            # get unpacked binary value as stripped string
            str_ = str(unpackedvalue[0], STR_CODING, errors='ignore')
            # split into single or multiple list elements delimted by \0
            set_max = state.CONFIG['info'].text_index(hardware, 'SET_MAX')
            sarray = str_.split('\x00', set_max)

        if isinstance(sarray, list):
            # strip trailing \0 bytes
            sarray = [element.rstrip('\x00') for element in sarray]
            if strindex is None:
                # single string
                str_ = sarray[0]
            else:
                # indexed string
                try:
                    str_ = sarray[strindex+idxoffset]
                except (IndexError, TypeError):
                    str_ = ""

        if maxlength:
            if compressed_str:
                if fieldname == 'rules':
                    # re-combine compressed string: \x00 + data
                    value_ = '\x00' + str_
                elif fieldname == 'script':
                    value_ = str_
            else:
                # remove unprintable char
                value_ = "".join(itertools.islice((c for c in str_ if c.isprintable() or c in ('\n', '\r', '\t')), maxlength))

    return value_

def set_fieldvalue(fielddef: FieldDef, dobj: bytearray, addr: int, value: object) -> bytearray:
    """

    Settings data with a single field value written into it.

    """

    format_ = fielddef.format
    formatcnt = get_formatcount(format_)
    singletype, bitsize = get_formattype(format_)
    if format_[-1:].lower() not in ['s', 'p', 'f']:
        addr += (bitsize // 8) * formatcnt
        for _ in range(0, formatcnt):
            addr -= (bitsize // 8)
            maxunsigned = ((2**bitsize) - 1)
            maxsigned = ((2**bitsize)>>1)-1
            val = value & maxunsigned
            if isinstance(value, int) and value < 0 and val > maxsigned:
                val = ((maxunsigned+1)-val) * (-1)
            try:
                struct.pack_into(singletype, dobj, addr, val)
            except struct.error as err:
                log(msg=f"Single type {err} [fielddef={fielddef}, addr=0x{addr:04x}, value={val}] - skipped!", type_=LogType.WARNING)
            value >>= bitsize
    else:
        try:
            struct.pack_into(format_, dobj, addr, value)
        except struct.error as err:
            log(msg=f"String type {err} [fielddef={fielddef}, addr=0x{addr:04x}, value={value} - skipped!", type_=LogType.WARNING)

    return dobj

def get_field(dobj: bytes | bytearray, config_version: int, fieldname: str | None, fielddef: FieldDef, raw: bool = False, addroffset: int = 0, ignoregroup: bool = False, converter: bool = True) -> object:
    """

    Value or value mapping of a field, filtered by group and converted unless reading raw values.

    """

    valuemapping = None

    if fieldname == SETTINGVAR or str(fieldname).startswith('/'):    # '/' = setting file definition
        return valuemapping

    # get field definition
    hardware = fielddef.hardware
    format_ = fielddef.format
    baseaddr = fielddef.address.base
    strindex = fielddef.strindex
    arraydef = fielddef.data.array
    group = fielddef.data.command.group if fielddef.data.command else None

    # filter hardware
    if not HARDWARE.match(hardware, config_version):
        return valuemapping

    # filter groups
    if not ignoregroup and not is_filtergroup(group):
        return valuemapping

    # <arraydef> contains a integer list
    if arraydef:
        arraymapping = []
        offset = 0
        for i in range(0, arraydef[0]):
            subfielddef = get_subfielddef(fielddef)
            length = get_fieldlength(subfielddef)
            if length != 0:
                if strindex is not None:
                    value = get_field(dobj, config_version, fieldname, subfielddef, raw=raw, addroffset=i, ignoregroup=ignoregroup, converter=converter)
                else:
                    value = get_field(dobj, config_version, fieldname, subfielddef, raw=raw, addroffset=addroffset+offset, ignoregroup=ignoregroup, converter=converter)
                arraymapping.append(value)
            offset += length
        # filter arrays containing only None
        if sum(map(lambda element: element is None, arraymapping)) == len(arraymapping):
            return valuemapping
        valuemapping = arraymapping

    # <format> contains a dict
    elif isinstance(format_, dict):
        mapping_value = {}
        # -> iterate through format
        for name in format_:
            value = None
            value = get_field(dobj, config_version, name, format_[name], raw=raw, addroffset=addroffset, ignoregroup=ignoregroup, converter=converter)
            if value is not None:
                mapping_value[name] = value
        # copy complete returned mapping
        valuemapping = copy.deepcopy(mapping_value)

    # a simple value
    elif get_fieldlength(fielddef) != 0:
        if strindex is not None:
            value = get_fieldvalue(fieldname, fielddef, dobj, baseaddr, addroffset)
        else:
            value = get_fieldvalue(fieldname, fielddef, dobj, baseaddr+addroffset)
        if converter:
            readmapping = read_converter(value, fielddef, raw=raw)
            if readmapping is False:
                return valuemapping
            valuemapping = readmapping
        else:
            valuemapping = value

    return valuemapping


def set_field(dobj: bytearray, config_version: int, fieldname: str, fielddef: FieldDef, restoremapping: object, addroffset: int = 0, filename: str = "") -> bytearray:
    """

    Settings data with the restored value of a field written into it.

    """

    # cast unicode
    fieldname = str(fieldname)

    if fieldname == SETTINGVAR or fieldname.startswith('/'):    # '/' = setting file definition
        return dobj

    hardware = fielddef.hardware
    format_ = fielddef.format
    baseaddr = fielddef.address.base
    bits = fielddef.address.bits
    bitshift = fielddef.address.bitshift
    strindex = fielddef.strindex
    arraydef = fielddef.data.array
    group = fielddef.data.command.group if fielddef.data.command else None
    writeconverter = fielddef.converter.write

    # filter hardware
    if not HARDWARE.match(hardware, config_version):
        return dobj

    # filter groups
    if not is_filtergroup(group):
        return dobj

    # do not write readonly values
    if writeconverter is False:
        return dobj

    # <arraydef> contains a list
    if arraydef:
        offset = 0
        try:
            if len(restoremapping) > arraydef[0]:
                log(msg=f"file '{filename}' array '{fieldname}[{len(restoremapping)}]' exceeds max number of elements [{arraydef[0]}]", type_=LogType.WARNING)
            for i in range(0, arraydef[0]):
                subfielddef = get_subfielddef(fielddef)
                length = get_fieldlength(subfielddef)
                if length != 0:
                    if i >= len(restoremapping): # restoremapping data list may be shorter than definition
                        break
                    subrestore = restoremapping[i]
                    if strindex is not None:
                        dobj = set_field(dobj, config_version, fieldname, subfielddef, subrestore, addroffset=i, filename=filename)
                    else:
                        dobj = set_field(dobj, config_version, fieldname, subfielddef, subrestore, addroffset=addroffset+offset, filename=filename)
                offset += length
        except (TypeError, IndexError, KeyError, ValueError, struct.error):
            log(msg=f"file '{filename}' array '{fieldname}' couldn't restore, format has changed! Restore value contains {type(restoremapping)} but an array of size [{arraydef[0]}] is expected", type_=LogType.WARNING)

    # <format> contains a dict
    elif isinstance(format_, dict):
        for name, rm_fielddef in format_.items():    # -> iterate through format
            try:
                restoremap = restoremapping.get(name, None)
            except AttributeError:
                restoremap = None
            if restoremap is not None:
                dobj = set_field(dobj, config_version, name, rm_fielddef, restoremap, addroffset=addroffset, filename=filename)

    # a simple value
    else:
        valid = True
        err_text = ""
        errformat = ""

        min_, max_ = get_fieldminmax(fielddef)
        value = _value = None
        skip = False

        # simple char value
        if format_[-1:] in ['c']:
            try:
                value = write_converter(restoremapping.encode(STR_CODING)[0], fielddef)
            except (AttributeError, IndexError, ValueError) as err:    # no str, empty str, not encodable
                err_text = str(err)
                valid = False

        # bool
        elif format_[-1:] in ['?']:
            try:
                value = write_converter(bool(restoremapping), fielddef)
            except (TypeError, ValueError) as err:
                err_text = str(err)
                valid = False

        # integer
        elif format_[-1:] in ['b', 'B', 'h', 'H', 'i', 'I', 'l', 'L', 'q', 'Q', 'P']:
            value = write_converter(restoremapping, fielddef)
            if isinstance(value, str):
                value = int(value, 0)
            else:
                try:
                    value = int(value)
                except (TypeError, ValueError, OverflowError) as err:   # e.g. None, list, nan, inf
                    err_text = f"field '{fieldname}' couldn't restore, format may has changed! {err}"
                    valid = False

            if valid:
                # bits
                if bits != 0:
                    bitvalue = value
                    value = struct.unpack_from(format_, dobj, baseaddr+addroffset)[0]
                    # validate restoremapping value
                    valid = validate_value(bitvalue, fielddef)
                    if not valid:
                        err_text = "valid bit range exceeding"
                        value = bitvalue
                    else:
                        mask = (1<<bits)-1
                        if bitvalue > mask:
                            min_ = 0
                            max_ = mask
                            _value = bitvalue
                            valid = False
                        else:
                            if bitshift >= 0:
                                bitvalue <<= bitshift
                                mask <<= bitshift
                            else:
                                bitvalue >>= abs(bitshift)
                                mask >>= abs(bitshift)
                            value &= (0xffffffff ^ mask)
                            value |= bitvalue

                # full size values
                else:
                    # validate restoremapping function
                    valid = validate_value(value, fielddef)
                    if not valid:
                        err_text = "valid range exceeding"
                    _value = value

        # float
        elif format_[-1:] in ['f', 'd']:
            try:
                value = write_converter(float(restoremapping), fielddef)
            except (ValueError, TypeError, ArithmeticError):
                valid = False

        # string
        elif format_[-1:].lower() in ['s', 'p']:
            # pay attention of compressed strings in script/rules
            if len(restoremapping) > 4 and restoremapping[0] == '\x00':
                value = b'\x00' + bytes.fromhex(restoremapping[1:])
            else:
                value = write_converter(restoremapping.encode(STR_CODING), fielddef)
            err_text = "string length exceeding"
            if value is not None and not isinstance(value, bool):
                max_ -= 1
                valid = min_ <= len(value) <= max_
            else:
                skip = True
                valid = True
            # handle indexed strings
            if strindex is not None:
                # unpack index str from source baseaddr into str_
                unpackedvalue = struct.unpack_from(format_, dobj, baseaddr)
                str_ = str(unpackedvalue[0], STR_CODING, errors='ignore')
                # split into separate string values
                sarray = str_.split('\x00')
                # limit to SET_MAX
                set_max = state.CONFIG['info'].text_index(hardware, 'SET_MAX')
                if len(sarray) >= set_max:
                    delrange = len(sarray) - set_max
                    if delrange > 0:
                        del sarray[-delrange:]
                else:
                    # text pool contains fewer strings than expected: complete with empty strings (as decoding does)
                    sarray.extend([''] * (set_max - len(sarray)))
                if not isinstance(value, str):
                    value = str(value, STR_CODING, errors='ignore')
                # remember possible value changes
                prevvalue = sarray[strindex+addroffset]
                curvalue = value
                # change indexed string
                sarray[strindex+addroffset] = value
                # convert back to binary string stream
                new_value = '\0'.join(sarray).encode(STR_CODING)
                if len(new_value) > get_fieldlength(fielddef):
                    err_text = f"Text pool overflow by {len(new_value) - get_fieldlength(fielddef)} chars (max {get_fieldlength(fielddef)})"
                    valid = False
                else:
                    value = new_value

        if value is None and not skip:
            # None is an invalid value
            valid = False

        if valid is None and not skip:
            # validate against object type size
            valid = min_ <= value <= max_
            if not valid:
                err_text = "type range exceeding"
                errformat = " [{smin}, {smax}]"

        if _value is None:
            # copy value before possible change below
            _value = value

        if isinstance(_value, str):
            _value = f"'{_value}'"

        if valid:
            if not skip:
                if fieldname not in ('cfg_crc', 'cfg_crc32', 'cfg_timestamp', '_'):
                    if strindex is not None:
                        # do not use address offset for indexed strings
                        dobj = set_fieldvalue(fielddef, dobj, baseaddr, value)
                    else:
                        prevvalue = get_fieldvalue(fieldname, fielddef, dobj, baseaddr+addroffset)
                        dobj = set_fieldvalue(fielddef, dobj, baseaddr+addroffset, value)
                        curvalue = get_fieldvalue(fieldname, fielddef, dobj, baseaddr+addroffset)
                    if prevvalue != curvalue and state.OPTIONS.verbose:
                        if isinstance(prevvalue, str):
                            prevvalue = f'"{prevvalue}"'
                        if isinstance(curvalue, str):
                            curvalue = f'"{curvalue}"'
                        log(msg=f"Value for '{fieldname}' changed from {prevvalue} to {curvalue}", type_=LogType.INFO)
        else:
            sformat = "file '{sfile}' - {{'{sname}': {svalue}}} ({serror})"+errformat
            log(msg=sformat.format(sfile=filename, sname=fieldname, serror=err_text, svalue=_value, smin=min_, smax=max_), type_=LogType.WARNING)

    return dobj


def set_cmnd(cmnds: dict[str, list[str]], config_version: int, fieldname: str, fielddef: FieldDef, valuemapping: dict[str, object], mappedvalue: object, addroffset: int = 0, idx: list[int] | None = None) -> dict[str, list[str]]:
    """

    Tasmota command mapping extended with the commands setting one field value.

    """

    def set_cmnds(cmnds: dict[str, list[str]], group: str | None, value: object, idx: list[int] | None, fielddef: FieldDef) -> dict[str, list[str]]:
        """

        Append the Tasmota command or commands of a value to its group.

        """

        cmnd = cmnd_converter(value, idx, fielddef)
        if group is not None and cmnd is not None:
            if group not in cmnds:
                cmnds[group] = []
            if isinstance(cmnd, list):
                cmnds[group].extend(cmnd)
            else:
                cmnds[group].append(cmnd)
        return cmnds

    # cast unicode
    fieldname = str(fieldname)

    if fieldname == SETTINGVAR:
        return cmnds

    hardware = fielddef.hardware
    format_ = fielddef.format
    arraydef = fielddef.data.array
    group = fielddef.data.command.group if fielddef.data.command else None

    # filter hardware
    if not HARDWARE.match(hardware, config_version):
        return cmnds

    # filter groups
    if not is_filtergroup(group):
        return cmnds

    # <arraydef> contains a list
    if arraydef:
        if idx is None:
            idx = []
        idx.append(0)
        offset = 0
        if len(mappedvalue) > arraydef[0]:
            log(msg=f"array '{fieldname}[{len(mappedvalue)}]' exceeds max number of elements [{arraydef[0]}]", type_=LogType.WARNING)
        for i in range(0, arraydef[0]):
            subfielddef = get_subfielddef(fielddef)
            length = get_fieldlength(subfielddef)
            if length != 0:
                if i >= len(mappedvalue): # mappedvalue data list may be shorter than definition
                    break
                subrestore = mappedvalue[i]
                idx[len(idx)-1] = i
                cmnds = set_cmnd(cmnds, config_version, fieldname, subfielddef, valuemapping, subrestore, addroffset=addroffset+offset, idx=idx)
            offset += length
        if idx is not None:
            idx.pop(len(idx)-1)
        if len(idx) == 0:
            idx = None

    # <format> contains a dict
    elif isinstance(format_, dict):
        for name, rm_fielddef in format_.items():    # -> iterate through format
            mapped = mappedvalue.get(name, None)
            if mapped is not None:
                cmnds = set_cmnd(cmnds, config_version, name, rm_fielddef, valuemapping, mapped, addroffset=addroffset, idx=idx)

    # a simple value
    elif isinstance(mappedvalue, (str, bool, int, float)):
        if group is not None:
            group = group.title()
        tasmotacmnd = fielddef.data.command.tasmota if fielddef.data.command else None
        if not isinstance(tasmotacmnd, list) and isinstance(mappedvalue, str) and len(mappedvalue) > 4 and mappedvalue[0] == '\x00':
            # compressed string
            mappedvalue = uncompress_string(mappedvalue)
        cmnds = set_cmnds(cmnds, group, mappedvalue, idx, fielddef)

    return cmnds


def uncompress_string(value: str) -> str:
    """

    Text of the hex encoded Unishox string a compressed rule or script is stored as.

    """

    compressed = bytes.fromhex(value[1:])[1:]
    uncompressed = bytearray(SCRIPT_SIZE)
    Unishox().decompress(compressed, len(compressed), uncompressed, len(uncompressed))

    return decoded_text(uncompressed)
