"""Behaviour tests for the setting field definition helpers."""

import argparse
import sys

import pytest
import pydantic

from decode_config import models, state
from decode_config.constants import HIDDEN_PASSWORD
from decode_config.converters import cmnd_converter, read_converter, write_converter
from decode_config.fielddef import exec_function, get_fieldlength, get_fieldminmax, get_formatcount, get_formattype, get_subfielddef, validate_value
from decode_config.hardware import Esp
from decode_config.helpers import passwordread
from decode_config.tests.support import fielddef


ESP82 = Esp.ESP82


@pytest.fixture
def args(monkeypatch):
    """Empty argument namespace replacing the module global."""
    namespace = argparse.Namespace(jsonhidepw=False)
    monkeypatch.setattr(state, "ARGS", namespace)
    return namespace


@pytest.fixture
def config(monkeypatch):
    """Runtime configuration with an empty template replacing the module global."""
    info = models.ConfigInfo(hardware=0, version=0, template_version=0, template_size=0, template={}, textpools={})
    runtime = {"valuemapping": {}, "info": info}
    monkeypatch.setattr(state, "CONFIG", runtime)
    return runtime


@pytest.fixture
def textpool(monkeypatch):
    """Runtime configuration with a text index pool replacing the module global."""
    textpools = {"TEXTINDEX_ESP82xx": ["POOL_ONE", "POOL_TWO", "SET_MAX"]}
    info = models.ConfigInfo(hardware=0, version=0, template_version=0, template_size=0, template={}, textpools=textpools)
    runtime = {"valuemapping": {}, "info": info}
    monkeypatch.setattr(state, "CONFIG", runtime)
    return runtime


def test_fielddef_reads_a_four_item_definition():
    field = fielddef(ESP82, "B", 0x04, None)
    assert field.hardware == ESP82
    assert field.format == "B"
    assert field.address.base == 0x04
    assert field.data.array is None
    assert field.converter.read is None


def test_fielddef_reads_a_five_item_definition_with_converter():
    field = fielddef(ESP82, "B", 0x04, None, passwordread)
    assert field.converter.read is passwordread
    assert field.converter.write is None


def test_fielddef_splits_a_read_write_converter_pair():
    field = fielddef(ESP82, "B", 0x04, None, ("$ + 1", "$ - 1"))
    assert (field.converter.read, field.converter.write) == ("$ + 1", "$ - 1")


def test_fielddef_reads_a_dict_definition():
    field = fielddef(ESP82, {"sub": (ESP82, "B", 0x10, None)}, 0, None)
    assert field.format["sub"].address.base == 0x10


def test_fielddef_reads_bit_addressing():
    field = fielddef(ESP82, "L", [0x08, 3, 5], None)
    assert (field.address.base, field.address.bits, field.address.bitshift) == (0x08, 3, 5)


def test_fielddef_reads_a_validator_and_command():
    field = fielddef(ESP82, "B", 0x04, ([4], "$ < 10", ("Group", "Cmnd")))
    assert field.data.array == [4]
    assert field.data.validator == "$ < 10"
    assert (field.data.command.group, field.data.command.tasmota) == ("Group", "Cmnd")


def test_fielddef_turns_a_single_array_length_into_a_list():
    assert fielddef(ESP82, "B", 0x04, 4).data.array == [4]


def test_fielddef_resolves_a_text_pool_index(textpool):
    assert fielddef(ESP82, "s", [0x08, "POOL_TWO"], None).strindex == 1


def test_fielddef_reports_an_unknown_text_pool_index_as_minus_one(config):
    assert fielddef(ESP82, "s", [0x08, "POOL_MISSING"], None).strindex == -1


def test_fielddef_has_no_text_index_without_a_pool_name():
    assert fielddef(ESP82, "s", 0x08, None).strindex is None


@pytest.mark.parametrize(
    "definition",
    [
        None,
        "text",
        12,
        (ESP82, "B", 0x04),
        (ESP82, "B", 0x04, None, None, None),
        ("text", "B", 0x04, None),
        (ESP82, 12, 0x04, None),
        (ESP82, "B", [0x04, 1, 2, 3], None),
        (ESP82, "B", [0x04, "bits", 0], None),
        (ESP82, "B", [0x04, 1, "shift"], None),
        (ESP82, "B", "address", None),
        (ESP82, "B", None, None),
        (ESP82, "B", 0x04, (None, 12)),
        (ESP82, "B", 0x04, (None, None, ("group", 12))),
        (ESP82, "B", 0x04, (None, None, ("group", "CMND", "extra"))),
        (ESP82, "B", 0x04, (None, None, ("group",))),
        (ESP82, "B", 0x04, (None, None, (12, "CMND"))),
        (ESP82, "B", 0x04, "data"),
        (ESP82, "B", 0x04, None, ("read", "write", "extra")),
    ],
)
def test_fielddef_rejects_invalid_definitions(definition):
    with pytest.raises(pydantic.ValidationError):
        models.FieldDef.model_validate(definition)


def test_text_index_reads_the_position_in_the_text_pool(textpool):
    assert state.CONFIG['info'].text_index(ESP82, "POOL_TWO") == 1


def test_text_index_reports_unknown_names_as_minus_one(textpool):
    assert state.CONFIG['info'].text_index(ESP82, "POOL_MISSING") == -1


def test_text_index_reports_a_missing_pool_as_minus_one(config):
    assert state.CONFIG['info'].text_index(ESP82, "POOL_ONE") == -1


@pytest.mark.parametrize(
    "format_, count",
    [
        ("512s", 512),
        (" 16s", 16),
        ("s", 1),
        ("<L", 1),
        ("2s", 2),
        (None, 1),
        (12, 1),
    ],
)
def test_get_formatcount_reads_the_prefix(format_, count):
    assert get_formatcount(format_) == count


@pytest.mark.parametrize(
    "format_, formattype, bitsize",
    [
        ("512s", "s", 8),
        ("s", "s", 8),
        ("<L", "<L", 32),
        ("B", "B", 8),
        (None, None, 0),
    ],
)
def test_get_formattype_reads_the_type_and_element_size(format_, formattype, bitsize):
    assert get_formattype(format_) == (formattype, bitsize)


@pytest.mark.parametrize(
    "format_, minmax",
    [
        ("B", (0, 0xFF)),
        ("b", (-0x80, 0x7F)),
        ("H", (0, 0xFFFF)),
        ("h", (-0x8000, 0x7FFF)),
        ("<L", (0, 0xFFFFFFFF)),
        ("f", (sys.float_info.min, sys.float_info.max)),
        ("512s", (0, 512)),
        ("s", (0, 1)),
    ],
)
def test_get_fieldminmax_reports_the_value_range(format_, minmax):
    low, high = get_fieldminmax(fielddef(ESP82, format_, 0x04, None))
    assert (low, high) == minmax


def test_get_fieldminmax_scales_the_maximum_by_the_prefix_count():
    low, high = get_fieldminmax(fielddef(ESP82, "4B", 0x04, None))
    assert (low, high) == (0, 4 * 0xFF)


@pytest.mark.parametrize(
    "definition, length",
    [
        ((ESP82, "<L", 0x08, None), 4),
        ((ESP82, "512s", 0x100, None), 512),
        ((ESP82, "B", 0x08, [4]), 4),
        ((ESP82, "B", 0x08, [2, 3]), 6),
        ((ESP82, {"one": (ESP82, "B", 0x08, None), "two": (ESP82, "I", 0x0C, None)}, 0, None), 5),
        ((ESP82, {"one": (ESP82, "B", 0x08, None), "two": (ESP82, "I", 0x08, None)}, 0, None), 1),
    ],
)
def test_get_fieldlength_sums_the_field_size(definition, length):
    assert get_fieldlength(fielddef(*definition)) == length


def test_get_subfielddef_drops_the_outer_array_level():
    assert get_subfielddef(fielddef(ESP82, "B", 0x08, [2, 3])).data.array == [3]


def test_get_subfielddef_removes_the_array_at_the_last_level():
    assert get_subfielddef(fielddef(ESP82, "B", 0x08, [3])).data.array is None


def test_get_subfielddef_keeps_the_converter():
    subfield = get_subfielddef(fielddef(ESP82, "B", 0x08, [2], passwordread))
    assert subfield.converter.read is passwordread


def test_get_subfielddef_keeps_the_validator():
    subfield = get_subfielddef(fielddef(ESP82, "B", 0x08, ([2], "$ < 10")))
    assert subfield.data.validator == "$ < 10"


def test_get_subfielddef_keeps_the_rest_of_the_definition():
    subfield = get_subfielddef(fielddef(ESP82, "B", 0x08, [2, 3]))
    assert subfield.hardware == ESP82
    assert subfield.format == "B"
    assert subfield.address.base == 0x08


def test_validate_value_accepts_values_inside_the_expression_range():
    assert validate_value(9, fielddef(ESP82, "B", 0x04, (None, "$ < 10"))) is True


def test_validate_value_rejects_values_outside_the_expression_range():
    assert validate_value(11, fielddef(ESP82, "B", 0x04, (None, "$ < 10"))) is False


def test_validate_value_always_accepts_zero():
    assert validate_value(0, fielddef(ESP82, "B", 0x04, (None, "$ > 10"))) is True


def test_validate_value_treats_a_failing_validator_as_invalid():
    assert validate_value("text", fielddef(ESP82, "s", 0x04, (None, "$ < 10"))) is False


def test_validate_value_accepts_values_without_a_validator():
    assert validate_value(7, fielddef(ESP82, "B", 0x04, None)) is True


def test_exec_function_calls_a_callable_validator():
    assert exec_function(lambda value: value * 2, 5) == 10


def test_exec_function_passes_an_integer_index_to_a_callable():
    assert exec_function(lambda value, index: value + index, 5, 2) == 7


def test_exec_function_evaluates_a_string_with_the_value_macro(config):
    assert exec_function("$ * 2", 5) == 10


def test_exec_function_evaluates_a_string_with_the_valuemapping_macro(config):
    config["valuemapping"]["factor"] = 3
    assert exec_function("@['factor'] * $", 5) == 15


def test_exec_function_evaluates_a_string_with_the_index_macro(config):
    assert exec_function("#", 5, [2]) == 2


def test_read_converter_applies_the_read_converter(config):
    assert read_converter(5, fielddef(ESP82, "B", 0x04, None, "$ + 1")) == 6


def test_read_converter_skips_the_converter_for_raw_values(config):
    assert read_converter(5, fielddef(ESP82, "B", 0x04, None, "$ + 1"), raw=True) == 5


def test_read_converter_hides_a_disabled_field(config):
    assert read_converter(5, fielddef(ESP82, "B", 0x04, None, False)) is False


def test_read_converter_still_applies_the_password_converter_for_raw_values(args, config):
    args.jsonhidepw = True
    field = fielddef(ESP82, "s", 0x04, None, passwordread)
    assert read_converter("secret", field, raw=True) == HIDDEN_PASSWORD


def test_write_converter_applies_the_write_converter(config):
    assert write_converter(5, fielddef(ESP82, "B", 0x04, None, (None, "$ - 1"))) == 4


def test_write_converter_skips_the_converter_for_raw_values(config):
    field = fielddef(ESP82, "B", 0x04, None, (None, "$ - 1"))
    assert write_converter(5, field, raw=True) == 5


def test_write_converter_keeps_a_field_without_converter(config):
    assert write_converter(5, fielddef(ESP82, "B", 0x04, None)) == 5


def test_cmnd_converter_uses_the_tasmota_command(config):
    field = fielddef(ESP82, "B", 0x04, (None, None, ("Group", "'Cmnd {}'.format($)")))
    assert cmnd_converter(5, [1], field) == "Cmnd 5"


def test_cmnd_converter_repeats_the_command_for_each_name(config):
    field = fielddef(ESP82, "B", 0x04, (None, None, ("Group", ("'CmndA {}'.format($)", "'CmndB {}'.format($)"))))
    assert cmnd_converter(5, [1], field) == ["CmndA 5", "CmndB 5"]


def test_cmnd_converter_reports_no_command_without_a_command_definition(config):
    assert cmnd_converter(5, [1], fielddef(ESP82, "B", 0x04, None)) is None


def test_cmnd_converter_drops_a_hidden_password(config):
    field = fielddef(ESP82, "s", 0x04, None, passwordread)
    assert cmnd_converter(HIDDEN_PASSWORD, [1], field) is None


def test_cmnd_converter_keeps_a_visible_password(config):
    field = fielddef(ESP82, "s", 0x04, None, passwordread)
    assert cmnd_converter("secret", [1], field) == "secret"
