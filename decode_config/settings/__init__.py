# ======================================================================
# Settings mapping
# ======================================================================
"""
Settings dictionary

The Tasmota permanent setttings are stored in binary format using
'struct SYSCFG' defined in tasmota/include/tasmota_types.h.

decode-config handles the binary data described by this Settings
dictionary. The processing from/to Tasmota configuration data is
based on this dictionary.


    <setting> = { <name> : <def> }

    <name>: "string"
        key (string)
        for simply identifying value from Tasmota configuration this key has the same
        name as the structure element of tasmota/include/tasmota_types.h

    <def>:  ( <hardware>, <format>, <addrdef>, <datadef> [,<converter>] )
        tuple with 4 or 5 objects which describes the format, address and structure
        of the binary source.
        For optional values there are two possibilities: If the definition object is
        mandatory it could be None, for none-mandatory optional objects it can be omit.

            <hardware>: <int>
                hardware bitmask validation
                determines whether the setting is valid for a specific ESP platform (1) or not (0)

            <format>:   <formatstring> | <setting>
                data type & format definition

                <formatstring>: <string>
                    defines the use of data at <addrdef>
                    format is defined in 'struct module format string'
                    see https://docs.python.org/3/library/struct.html#format-strings
                <setting>:      <setting>
                    A dictionary describes a (sub)setting dictonary
                    and can recursively define another <setting>


            <addrdef>:  <baseaddr> | (<baseaddr>, <bits>, <bitshift>) | (<baseaddr>, <strindex>)
                address definition

                <baseaddr>: <uint>
                    The address (starting from 0) within binary config data.

                <bits>:     <uint>
                    number of bits used (positive integer)

                <bitshift>: <int>
                    bit shift <bitshift>:
                    <bitshift> >= 0: shift the result right
                    <bitshift> <  0: shift the result left

                <strindex>: <str>
                    name of the index into a set of strings delimited by \0
                    This will be dynamically extracted from the corresponding hardware index array for strings


            <datadef>:  <arraydef> | (<arraydef>, <validate> [,cmd])
                data definition

                <arraydef>: None | <dim> | [<dim>] | [<dim> ,<dim>...]
                    None:
                        single value
                    <dim>:  <uint>

                    [<dim>]
                        a one-dimensional array of size <n>

                    [<dim> ,<dim>...]
                        a one- or multi-dimensional array

                <validate>: None | <function>
                    value validation function

                <cmd>:  (<group>, <tasmotacmnd>) - optional
                    Tasmota command definition

                    <group>:        <string>
                        command group
                        There exists two special group names
                        INTERNAL - processed but invisible in group output
                        VIRTUAL  - must be used as group name for nested
                                   dict definition - invisible in group output

                    <tasmotacmnd>:   <function> | (<function>,...)
                        convert function into Tasmota cmnd function


            <converter>:    <readconverter> | (<readconverter>, <writeconverter>) -
                read/write converter

                <readconverter>:    None | False | <function>
                    Will be used in bin2mapping to convert values read
                    from the binary data object into mapping dictionary
                    None
                        indicates no read conversion
                    False
                        False indicates the value will be ignored
                    <function>
                        to convert value from binary object to JSON.
                        Can also return None|False with the same result
                        as using the constant above.

                <writeconverter>:   None | False | <function>
                    Will be used in mapping2bin to convert values read
                    from mapping dictionary before write to binary
                    data object
                    None
                        indicates no write conversion
                    False
                        False indicates the value is readonly and is not
                        written back into the binary Tasmota data.
                    <function>
                        to convert value from JSON back to binary object.
                        Can also return None|False with the same result
                        as using the constant above.


        Setting files (appended to the 4096 bytes config data)

            A <name> starting with '/' defines a Tasmota filesystem setting file (e.g. '/.drvset003'), the <format> is a dict
            of the struct members. The member <baseaddr> are relative to the file start (the crc32 at 0x000 is
            recalculated on restore, the member needs the converter (False, False)). The definitions are historized with
            the SETTING_x like the config data. The file is only decoded if its size matches the struct size of the SETTING_x.

        Common definitions

        <function>: <functionname> | <string> | None
            the name of an object to be called or a string to be evaluated

            <functionname>:
                <functionname> will be called with one or three parameter:
                if <arraydef> is None:
                    functionname(<value>)
                if <arraydef> is any <dim>:
                    functionname(<value>, <index>)

                <value>
                    setting value to be processed
                <index>
                    if <arraydef> is a one-dimensional array
                        int array index (starting from 0)
                    if <arraydef> is a multi-dimensional array
                        [int,int(,int...)]
                        array of current index (starting from 0)

            <string>
                A string will be evaluate as is. The following placeholder
                can be used for runtime replacements:
                '$':
                    will be replaced by the object mapping value
                '@':
                    can be used to reference another mapping value
                '#': (for <tasmotacmnd> only)
                    will be replace by
                    - int array index (<arraydef> is a one-dimensional)
                    - array of int array indexes (<arraydef> is a multi-dimensional)


        <string>:   'string' | "string"
            characters enclosed by ' or "

        <int>:      integer
             integer number in the range -2147483648 through 2147483647

        <uint>:     unsigned integer
             integer number in the range 0 through 4294967295

"""

from decode_config.constants import SETTINGVAR
from decode_config.fielddef import get_fielddef
from decode_config.models import Template
from decode_config.settings.legacy import SETTING_5_10_0, SETTING_5_11_0, SETTING_5_12_0, SETTING_5_13_1, SETTING_5_14_0, SETTING_6_0_0, SETTING_6_1_1, SETTING_6_2_1, SETTING_6_2_1_10, SETTING_6_2_1_14, SETTING_6_2_1_19, SETTING_6_2_1_2, SETTING_6_2_1_20, SETTING_6_2_1_3, SETTING_6_2_1_6, SETTING_6_3_0, SETTING_6_3_0_10, SETTING_6_3_0_11, SETTING_6_3_0_13, SETTING_6_3_0_14, SETTING_6_3_0_15, SETTING_6_3_0_16, SETTING_6_3_0_2, SETTING_6_3_0_4, SETTING_6_3_0_8, SETTING_6_4_0_2, SETTING_6_4_1_11, SETTING_6_4_1_13, SETTING_6_4_1_16, SETTING_6_4_1_17, SETTING_6_4_1_18, SETTING_6_4_1_4, SETTING_6_4_1_7, SETTING_6_4_1_8, SETTING_6_5_0_10, SETTING_6_5_0_11, SETTING_6_5_0_12, SETTING_6_5_0_15, SETTING_6_5_0_3, SETTING_6_5_0_6, SETTING_6_5_0_7, SETTING_6_5_0_9, SETTING_6_6_0_1, SETTING_6_6_0_10, SETTING_6_6_0_11, SETTING_6_6_0_12, SETTING_6_6_0_13, SETTING_6_6_0_14, SETTING_6_6_0_15, SETTING_6_6_0_18, SETTING_6_6_0_2, SETTING_6_6_0_20, SETTING_6_6_0_21, SETTING_6_6_0_3, SETTING_6_6_0_5, SETTING_6_6_0_6, SETTING_6_6_0_7, SETTING_6_6_0_8, SETTING_6_6_0_9
from decode_config.settings.v10_v12 import SETTING_10_0_0_1, SETTING_10_0_0_3, SETTING_10_0_0_4, SETTING_10_1_0_3, SETTING_10_1_0_5, SETTING_10_1_0_6, SETTING_11_0_0_3, SETTING_11_0_0_4, SETTING_11_0_0_5, SETTING_11_0_0_6, SETTING_11_0_0_7, SETTING_11_1_0_1, SETTING_11_1_0_2, SETTING_11_1_0_3, SETTING_11_1_0_4, SETTING_12_0_1_2, SETTING_12_0_2_2, SETTING_12_0_2_4, SETTING_12_1_0_1, SETTING_12_1_1_1, SETTING_12_1_1_2, SETTING_12_1_1_3, SETTING_12_1_1_5, SETTING_12_1_1_6, SETTING_12_2_0_2, SETTING_12_2_0_4, SETTING_12_2_0_5, SETTING_12_2_0_6, SETTING_12_3_1_1, SETTING_12_3_1_5, SETTING_12_4_0_2, SETTING_12_4_0_5, SETTING_12_5_0_1, SETTING_12_5_0_3
from decode_config.settings.v13_v16 import SETTING_13_0_0_1, SETTING_13_0_0_2, SETTING_13_1_0_1, SETTING_13_1_0_2, SETTING_13_1_0_4, SETTING_13_2_0_1, SETTING_13_2_0_2, SETTING_13_2_0_3, SETTING_13_3_0_2, SETTING_13_3_0_5, SETTING_13_4_0_1, SETTING_13_4_0_4, SETTING_14_0_0_2, SETTING_14_0_0_4, SETTING_14_1_0_2, SETTING_14_1_0_3, SETTING_14_1_0_4, SETTING_14_2_0_3, SETTING_14_2_0_4, SETTING_14_2_0_6, SETTING_14_3_0_2, SETTING_14_3_0_4, SETTING_14_3_0_5, SETTING_14_3_0_7, SETTING_14_4_1_1, SETTING_14_4_1_2, SETTING_14_4_1_3, SETTING_14_4_1_4, SETTING_14_6_0_1, SETTING_15_0_1_2, SETTING_15_0_1_3, SETTING_15_1_0_1, SETTING_15_1_0_3, SETTING_15_2_0_6, SETTING_15_4_0_1, SETTING_15_6_0_1, SETTING_15_6_0_2, SETTING_15_6_0_3, SETTING_16_0_0_2, SETTING_16_0_0_3, SETTING_16_0_0_4, SETTING_16_0_0_5, SETTING_16_0_0_7, SETTING_16_1_0_1
from decode_config.settings.v7_v9 import SETTING_7_0_0_1, SETTING_7_0_0_2, SETTING_7_0_0_3, SETTING_7_0_0_4, SETTING_7_0_0_5, SETTING_7_0_0_6, SETTING_7_1_2_2, SETTING_7_1_2_3, SETTING_7_1_2_5, SETTING_7_1_2_6, SETTING_8_0_0_1, SETTING_8_1_0_0, SETTING_8_1_0_1, SETTING_8_1_0_10, SETTING_8_1_0_11, SETTING_8_1_0_2, SETTING_8_1_0_3, SETTING_8_1_0_4, SETTING_8_1_0_5, SETTING_8_1_0_6, SETTING_8_1_0_9, SETTING_8_2_0_0, SETTING_8_2_0_3, SETTING_8_2_0_4, SETTING_8_2_0_6, SETTING_8_3_1_0, SETTING_8_3_1_1, SETTING_8_3_1_2, SETTING_8_3_1_3, SETTING_8_3_1_4, SETTING_8_3_1_5, SETTING_8_3_1_6, SETTING_8_3_1_7, SETTING_8_4_0_0, SETTING_8_4_0_1, SETTING_8_4_0_2, SETTING_8_4_0_3, SETTING_8_5_0_1, SETTING_8_5_1_0, SETTING_9_0_0_1, SETTING_9_0_0_2, SETTING_9_0_0_3, SETTING_9_1_0_0, SETTING_9_1_0_1, SETTING_9_1_0_2, SETTING_9_2_0_2, SETTING_9_2_0_3, SETTING_9_2_0_4, SETTING_9_2_0_5, SETTING_9_2_0_6, SETTING_9_2_0_7, SETTING_9_3_0_1, SETTING_9_3_1_1, SETTING_9_3_1_2, SETTING_9_3_1_3, SETTING_9_4_0_0, SETTING_9_4_0_3, SETTING_9_4_0_5, SETTING_9_4_0_6, SETTING_9_5_0_2, SETTING_9_5_0_3, SETTING_9_5_0_4, SETTING_9_5_0_5, SETTING_9_5_0_7, SETTING_9_5_0_8, SETTING_9_5_0_9
# ======================================================================
TEMPLATE_DATA = [
            (0x10010001,0x1000, SETTING_16_1_0_1),
            (0x10000007,0x1000, SETTING_16_0_0_7),
            (0x10000005,0x1000, SETTING_16_0_0_5),
            (0x10000004,0x1000, SETTING_16_0_0_4),
            (0x10000003,0x1000, SETTING_16_0_0_3),
            (0x10000002,0x1000, SETTING_16_0_0_2),
            (0x0F060003,0x1000, SETTING_15_6_0_3),
            (0x0F060002,0x1000, SETTING_15_6_0_2),
            (0x0F060001,0x1000, SETTING_15_6_0_1),
            (0x0F040001,0x1000, SETTING_15_4_0_1),
            (0x0F020006,0x1000, SETTING_15_2_0_6),
            (0x0F010003,0x1000, SETTING_15_1_0_3),
            (0x0F010001,0x1000, SETTING_15_1_0_1),
            (0x0F000103,0x1000, SETTING_15_0_1_3),
            (0x0F000102,0x1000, SETTING_15_0_1_2),
            (0x0E060001,0x1000, SETTING_14_6_0_1),
            (0x0E040104,0x1000, SETTING_14_4_1_4),
            (0x0E040103,0x1000, SETTING_14_4_1_3),
            (0x0E040102,0x1000, SETTING_14_4_1_2),
            (0x0E040101,0x1000, SETTING_14_4_1_1),
            (0x0E030007,0x1000, SETTING_14_3_0_7),
            (0x0E030005,0x1000, SETTING_14_3_0_5),
            (0x0E030004,0x1000, SETTING_14_3_0_4),
            (0x0E030002,0x1000, SETTING_14_3_0_2),
            (0x0E020006,0x1000, SETTING_14_2_0_6),
            (0x0E020004,0x1000, SETTING_14_2_0_4),
            (0x0E020003,0x1000, SETTING_14_2_0_3),
            (0x0E010004,0x1000, SETTING_14_1_0_4),
            (0x0E010003,0x1000, SETTING_14_1_0_3),
            (0x0E010002,0x1000, SETTING_14_1_0_2),
            (0x0E000004,0x1000, SETTING_14_0_0_4),
            (0x0E000002,0x1000, SETTING_14_0_0_2),
            (0x0D040004,0x1000, SETTING_13_4_0_4),
            (0x0D040001,0x1000, SETTING_13_4_0_1),
            (0x0D030005,0x1000, SETTING_13_3_0_5),
            (0x0D030002,0x1000, SETTING_13_3_0_2),
            (0x0D020003,0x1000, SETTING_13_2_0_3),
            (0x0D020002,0x1000, SETTING_13_2_0_2),
            (0x0D020001,0x1000, SETTING_13_2_0_1),
            (0x0D010004,0x1000, SETTING_13_1_0_4),
            (0x0D010002,0x1000, SETTING_13_1_0_2),
            (0x0D010001,0x1000, SETTING_13_1_0_1),
            (0x0D000002,0x1000, SETTING_13_0_0_2),
            (0x0D000001,0x1000, SETTING_13_0_0_1),
            (0x0C050003,0x1000, SETTING_12_5_0_3),
            (0x0C050001,0x1000, SETTING_12_5_0_1),
            (0x0C040005,0x1000, SETTING_12_4_0_5),
            (0x0C040002,0x1000, SETTING_12_4_0_2),
            (0x0C030105,0x1000, SETTING_12_3_1_5),
            (0x0C030101,0x1000, SETTING_12_3_1_1),
            (0x0C020006,0x1000, SETTING_12_2_0_6),
            (0x0C020005,0x1000, SETTING_12_2_0_5),
            (0x0C020004,0x1000, SETTING_12_2_0_4),
            (0x0C020002,0x1000, SETTING_12_2_0_2),
            (0x0C010106,0x1000, SETTING_12_1_1_6),
            (0x0C010105,0x1000, SETTING_12_1_1_5),
            (0x0C010103,0x1000, SETTING_12_1_1_3),
            (0x0C010102,0x1000, SETTING_12_1_1_2),
            (0x0C010101,0x1000, SETTING_12_1_1_1),
            (0x0C010001,0x1000, SETTING_12_1_0_1),
            (0x0C000204,0x1000, SETTING_12_0_2_4),
            (0x0C000202,0x1000, SETTING_12_0_2_2),
            (0x0C000002,0x1000, SETTING_12_0_1_2),
            (0x0B010004,0x1000, SETTING_11_1_0_4),
            (0x0B010003,0x1000, SETTING_11_1_0_3),
            (0x0B010002,0x1000, SETTING_11_1_0_2),
            (0x0B010001,0x1000, SETTING_11_1_0_1),
            (0x0B000007,0x1000, SETTING_11_0_0_7),
            (0x0B000006,0x1000, SETTING_11_0_0_6),
            (0x0B000005,0x1000, SETTING_11_0_0_5),
            (0x0B000004,0x1000, SETTING_11_0_0_4),
            (0x0B000003,0x1000, SETTING_11_0_0_3),
            (0x0A010006,0x1000, SETTING_10_1_0_6),
            (0x0A010005,0x1000, SETTING_10_1_0_5),
            (0x0A010003,0x1000, SETTING_10_1_0_3),
            (0x0A000004,0x1000, SETTING_10_0_0_4),
            (0x0A000003,0x1000, SETTING_10_0_0_3),
            (0x0A000001,0x1000, SETTING_10_0_0_1),
            (0x09050009,0x1000, SETTING_9_5_0_9),
            (0x09050008,0x1000, SETTING_9_5_0_8),
            (0x09050007,0x1000, SETTING_9_5_0_7),
            (0x09050005,0x1000, SETTING_9_5_0_5),
            (0x09050004,0x1000, SETTING_9_5_0_4),
            (0x09050003,0x1000, SETTING_9_5_0_3),
            (0x09050002,0x1000, SETTING_9_5_0_2),
            (0x09040006,0x1000, SETTING_9_4_0_6),
            (0x09040005,0x1000, SETTING_9_4_0_5),
            (0x09040003,0x1000, SETTING_9_4_0_3),
            (0x09040000,0x1000, SETTING_9_4_0_0),
            (0x09030103,0x1000, SETTING_9_3_1_3),
            (0x09030102,0x1000, SETTING_9_3_1_2),
            (0x09030101,0x1000, SETTING_9_3_1_1),
            (0x09030001,0x1000, SETTING_9_3_0_1),
            (0x09020007,0x1000, SETTING_9_2_0_7),
            (0x09020006,0x1000, SETTING_9_2_0_6),
            (0x09020005,0x1000, SETTING_9_2_0_5),
            (0x09020004,0x1000, SETTING_9_2_0_4),
            (0x09020003,0x1000, SETTING_9_2_0_3),
            (0x09020002,0x1000, SETTING_9_2_0_2),
            (0x09010002,0x1000, SETTING_9_1_0_2),
            (0x09010001,0x1000, SETTING_9_1_0_1),
            (0x09010000,0x1000, SETTING_9_1_0_0),
            (0x09000003,0x1000, SETTING_9_0_0_3),
            (0x09000002,0x1000, SETTING_9_0_0_2),
            (0x09000001,0x1000, SETTING_9_0_0_1),
            (0x08050100,0x1000, SETTING_8_5_1_0),
            (0x08050001,0x1000, SETTING_8_5_0_1),
            (0x08040003,0x1000, SETTING_8_4_0_3),
            (0x08040002,0x1000, SETTING_8_4_0_2),
            (0x08040001,0x1000, SETTING_8_4_0_1),
            (0x08040000,0x1000, SETTING_8_4_0_0),
            (0x08030107,0x1000, SETTING_8_3_1_7),
            (0x08030106,0x1000, SETTING_8_3_1_6),
            (0x08030105,0x1000, SETTING_8_3_1_5),
            (0x08030104,0x1000, SETTING_8_3_1_4),
            (0x08030103,0x1000, SETTING_8_3_1_3),
            (0x08030102,0x1000, SETTING_8_3_1_2),
            (0x08030101,0x1000, SETTING_8_3_1_1),
            (0x08030100,0x1000, SETTING_8_3_1_0),
            (0x08020006,0x1000, SETTING_8_2_0_6),
            (0x08020004,0x1000, SETTING_8_2_0_4),
            (0x08020003,0x1000, SETTING_8_2_0_3),
            (0x08020000,0x1000, SETTING_8_2_0_0),
            (0x0801000B,0x1000, SETTING_8_1_0_11),
            (0x0801000A,0x1000, SETTING_8_1_0_10),
            (0x08010009,0x1000, SETTING_8_1_0_9),
            (0x08010006,0x1000, SETTING_8_1_0_6),
            (0x08010005,0x1000, SETTING_8_1_0_5),
            (0x08010004,0x1000, SETTING_8_1_0_4),
            (0x08010003,0x1000, SETTING_8_1_0_3),
            (0x08010002,0x1000, SETTING_8_1_0_2),
            (0x08010001,0x1000, SETTING_8_1_0_1),
            (0x08010000,0x1000, SETTING_8_1_0_0),
            (0x08000001,0x1000, SETTING_8_0_0_1),
            (0x07010206,0x1000, SETTING_7_1_2_6),
            (0x07010205,0x1000, SETTING_7_1_2_5),
            (0x07010203,0x1000, SETTING_7_1_2_3),
            (0x07010202,0x1000, SETTING_7_1_2_2),
            (0x07000006,0x1000, SETTING_7_0_0_6),
            (0x07000005,0x1000, SETTING_7_0_0_5),
            (0x07000004,0x1000, SETTING_7_0_0_4),
            (0x07000003,0x1000, SETTING_7_0_0_3),
            (0x07000002,0x1000, SETTING_7_0_0_2),
            (0x07000001,0x1000, SETTING_7_0_0_1),
            (0x06060015,0x1000, SETTING_6_6_0_21),
            (0x06060014,0x1000, SETTING_6_6_0_20),
            (0x06060012,0x1000, SETTING_6_6_0_18),
            (0x0606000F,0x1000, SETTING_6_6_0_15),
            (0x0606000E,0x1000, SETTING_6_6_0_14),
            (0x0606000D,0x1000, SETTING_6_6_0_13),
            (0x0606000C,0x1000, SETTING_6_6_0_12),
            (0x0606000B,0x1000, SETTING_6_6_0_11),
            (0x0606000A,0x1000, SETTING_6_6_0_10),
            (0x06060009,0x1000, SETTING_6_6_0_9),
            (0x06060008,0x1000, SETTING_6_6_0_8),
            (0x06060007,0x1000, SETTING_6_6_0_7),
            (0x06060006, 0xe00, SETTING_6_6_0_6),
            (0x06060005, 0xe00, SETTING_6_6_0_5),
            (0x06060003, 0xe00, SETTING_6_6_0_3),
            (0x06060002, 0xe00, SETTING_6_6_0_2),
            (0x06060001, 0xe00, SETTING_6_6_0_1),
            (0x0605000F, 0xe00, SETTING_6_5_0_15),
            (0x0605000C, 0xe00, SETTING_6_5_0_12),
            (0x0605000B, 0xe00, SETTING_6_5_0_11),
            (0x0605000A, 0xe00, SETTING_6_5_0_10),
            (0x06050009, 0xe00, SETTING_6_5_0_9),
            (0x06050007, 0xe00, SETTING_6_5_0_7),
            (0x06050006, 0xe00, SETTING_6_5_0_6),
            (0x06050003, 0xe00, SETTING_6_5_0_3),
            (0x06040112, 0xe00, SETTING_6_4_1_18),
            (0x06040111, 0xe00, SETTING_6_4_1_17),
            (0x06040110, 0xe00, SETTING_6_4_1_16),
            (0x0604010D, 0xe00, SETTING_6_4_1_13),
            (0x0604010B, 0xe00, SETTING_6_4_1_11),
            (0x06040108, 0xe00, SETTING_6_4_1_8),
            (0x06040107, 0xe00, SETTING_6_4_1_7),
            (0x06040104, 0xe00, SETTING_6_4_1_4),
            (0x06040002, 0xe00, SETTING_6_4_0_2),
            (0x06030010, 0xe00, SETTING_6_3_0_16),
            (0x0603000F, 0xe00, SETTING_6_3_0_15),
            (0x0603000E, 0xe00, SETTING_6_3_0_14),
            (0x0603000D, 0xe00, SETTING_6_3_0_13),
            (0x0603000B, 0xe00, SETTING_6_3_0_11),
            (0x0603000A, 0xe00, SETTING_6_3_0_10),
            (0x06030008, 0xe00, SETTING_6_3_0_8),
            (0x06030004, 0xe00, SETTING_6_3_0_4),
            (0x06030002, 0xe00, SETTING_6_3_0_2),
            (0x06030000, 0xe00, SETTING_6_3_0),
            (0x06020114, 0xe00, SETTING_6_2_1_20),
            (0x06020113, 0xe00, SETTING_6_2_1_19),
            (0x0602010E, 0xe00, SETTING_6_2_1_14),
            (0x0602010A, 0xe00, SETTING_6_2_1_10),
            (0x06020106, 0xe00, SETTING_6_2_1_6),
            (0x06020103, 0xe00, SETTING_6_2_1_3),
            (0x06020102, 0xe00, SETTING_6_2_1_2),
            (0x06020100, 0xe00, SETTING_6_2_1),
            (0x06010100, 0xe00, SETTING_6_1_1),
            (0x06000000, 0xe00, SETTING_6_0_0),
            (0x050e0000, 0xa00, SETTING_5_14_0),
            (0x050d0100, 0xa00, SETTING_5_13_1),
            (0x050c0000, 0x670, SETTING_5_12_0),
            (0x050b0000, 0x670, SETTING_5_11_0),
            (0x050a0000, 0x670, SETTING_5_10_0),
           ]

SETTINGS = [Template(version=version, size=size, settings=settings) for version, size, settings in TEMPLATE_DATA]

def check_setting_definition():
    """
    Check complete setting definition history

    @return: True if ok
    """
    for cfg in SETTINGS:
        setting = cfg.settings
        for key in setting:
            if key != SETTINGVAR:
                fielddef = setting[key]
                get_fielddef(fielddef)

    return True
