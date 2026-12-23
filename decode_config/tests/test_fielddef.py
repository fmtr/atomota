"""Behaviour tests for the setting field definition helpers."""

import argparse
import sys

import pytest

from decode_config import core, state


ESP82 = core.Esp.ESP82


@pytest.fixture
def args(monkeypatch):
    """Empty argument namespace replacing the module global."""
    namespace = argparse.Namespace(jsonhidepw=False)
    monkeypatch.setattr(state, "ARGS", namespace)
    return namespace


@pytest.fixture
def config(monkeypatch):
    """Runtime configuration with an empty template replacing the module global."""
    runtime = {"valuemapping": {}, "info": core.ConfigInfo(hardware=0, version=0, template_version=0, template_size=0, template={})}
    monkeypatch.setattr(state, "CONFIG", runtime)
    return runtime


@pytest.fixture
def textpool(monkeypatch):
    """Runtime configuration with a text index pool replacing the module global."""
    template = {core.SETTINGVAR: {"TEXTINDEX_ESP82xx": ["POOL_ONE", "POOL_TWO", "SET_MAX"]}}
    runtime = {"valuemapping": {}, "info": core.ConfigInfo(hardware=0, version=0, template_version=0, template_size=0, template=template)}
    monkeypatch.setattr(state, "CONFIG", runtime)
    return runtime


def test_get_fielddef_reads_a_four_item_definition():
    fielddef = (ESP82, "B", 0x04, None)
    assert core.get_fielddef(fielddef, fields="hardware, format_, baseaddr, datadef") == (ESP82, "B", 0x04, None)


def test_get_fielddef_reads_a_five_item_definition_with_converter():
    fielddef = (ESP82, "B", 0x04, None, core.passwordread)
    assert core.get_fielddef(fielddef, fields="readconverter") == core.passwordread


def test_get_fielddef_splits_a_read_write_converter_pair():
    fielddef = (ESP82, "B", 0x04, None, ("$ + 1", "$ - 1"))
    assert core.get_fielddef(fielddef, fields="readconverter, writeconverter") == ("$ + 1", "$ - 1")


def test_get_fielddef_reads_a_dict_definition():
    fielddef = (ESP82, {"sub": (ESP82, "B", 0x10, None)}, None, None)
    assert core.get_fielddef(fielddef, fields="format_") == {"sub": (ESP82, "B", 0x10, None)}


@pytest.mark.parametrize(
    "fielddef",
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
        (ESP82, "B", 0x04, (None, 12)),
        (ESP82, "B", 0x04, (None, None, ("group", 12))),
        (ESP82, "B", 0x04, (None, None, ("group", "CMND", "extra"))),
        (ESP82, "B", 0x04, (None, None, ("group",))),
        (ESP82, "B", 0x04, (None, None, (12, "CMND"))),
        (ESP82, "B", 0x04, "data"),
        (ESP82, "B", 0x04, (None, 12)),
        (ESP82, "B", 0x04, None, ("read", "write", "extra")),
    ],
)
def test_get_fielddef_rejects_invalid_definitions(fielddef):
    with pytest.raises(SyntaxError):
        core.get_fielddef(fielddef)


def test_get_fielddef_turns_a_single_array_length_into_a_list():
    fielddef = (ESP82, "B", 0x04, 4)
    assert core.get_fielddef(fielddef, fields="arraydef") == [4]


def test_get_fielddef_reads_bit_addressing():
    fielddef = (ESP82, "L", [0x08, 3, 5], None)
    assert core.get_fielddef(fielddef, fields="baseaddr, bits, bitshift") == (0x08, 3, 5)


def test_get_fielddef_resolves_a_text_pool_index(textpool):
    fielddef = (ESP82, "s", [0x08, "POOL_TWO"], None)
    assert core.get_fielddef(fielddef, fields="strindex") == 1


def test_get_fielddef_reports_an_unknown_text_pool_index_as_minus_one(config):
    fielddef = (ESP82, "s", [0x08, "POOL_MISSING"], None)
    assert core.get_fielddef(fielddef, fields="strindex") == -1


def test_get_fielddef_reads_a_validator_and_command():
    fielddef = (ESP82, "B", 0x04, ([4], "$ < 10", ("Group", "Cmnd")))
    assert core.get_fielddef(fielddef, fields="validate, group, tasmotacmnd") == ("$ < 10", "Group", "Cmnd")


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
    assert core.get_formatcount(format_) == count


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
    assert core.get_formattype(format_) == (formattype, bitsize)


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
    low, high = core.get_fieldminmax((ESP82, format_, 0x04, None))
    assert (low, high) == minmax


def test_get_fieldminmax_scales_the_maximum_by_the_prefix_count():
    low, high = core.get_fieldminmax((ESP82, "4B", 0x04, None))
    assert (low, high) == (0, 4 * 0xFF)


@pytest.mark.parametrize(
    "fielddef, length",
    [
        ((ESP82, "<L", 0x08, None), 4),
        ((ESP82, "512s", 0x100, None), 512),
        ((ESP82, "B", 0x08, [4]), 4),
        ((ESP82, "B", 0x08, [2, 3]), 6),
        ((ESP82, {"one": (ESP82, "B", 0x08, None), "two": (ESP82, "I", 0x0C, None)}, None, None), 5),
        ((ESP82, {"one": (ESP82, "B", 0x08, None), "two": (ESP82, "I", 0x08, None)}, None, None), 1),
    ],
)
def test_get_fieldlength_sums_the_field_size(fielddef, length):
    assert core.get_fieldlength(fielddef) == length


def test_get_subfielddef_drops_the_outer_array_level():
    assert core.get_subfielddef((ESP82, "B", 0x08, [2, 3])) == (ESP82, "B", 0x08, [3])


def test_get_subfielddef_removes_the_array_at_the_last_level():
    assert core.get_subfielddef((ESP82, "B", 0x08, [3])) == (ESP82, "B", 0x08, None)


def test_get_subfielddef_keeps_the_converter():
    fielddef = (ESP82, "B", 0x08, [2], core.passwordread)
    assert core.get_subfielddef(fielddef) == (ESP82, "B", 0x08, None, core.passwordread)


def test_get_subfielddef_keeps_the_validator():
    fielddef = (ESP82, "B", 0x08, ([2], "$ < 10"))
    assert core.get_subfielddef(fielddef) == (ESP82, "B", 0x08, (None, "$ < 10"))


def test_validate_value_accepts_values_inside_the_expression_range():
    assert core.validate_value(9, (ESP82, "B", 0x04, (None, "$ < 10"))) is True


def test_validate_value_rejects_values_outside_the_expression_range():
    assert core.validate_value(11, (ESP82, "B", 0x04, (None, "$ < 10"))) is False


def test_validate_value_always_accepts_zero():
    assert core.validate_value(0, (ESP82, "B", 0x04, (None, "$ > 10"))) is True


def test_validate_value_accepts_a_callable_validator():
    fielddef = (ESP82, "B", 0x04, (None, lambda value: value % 2 == 0))
    assert core.validate_value(4, fielddef) is True
    assert core.validate_value(5, fielddef) is False


def test_validate_value_treats_a_failing_validator_as_invalid():
    assert core.validate_value("text", (ESP82, "s", 0x04, (None, "$ < 10"))) is False


def test_validate_value_accepts_values_without_a_validator():
    assert core.validate_value(7, (ESP82, "B", 0x04, None)) is True


def test_get_strindex_reads_the_position_in_the_text_pool(textpool):
    assert core.get_strindex(ESP82, "POOL_TWO") == 1


def test_get_strindex_reports_unknown_names_as_minus_one(textpool):
    assert core.get_strindex(ESP82, "POOL_MISSING") == -1


def test_get_strindex_reports_a_missing_pool_as_minus_one(config):
    assert core.get_strindex(ESP82, "POOL_ONE") == -1


def test_exec_function_calls_a_callable_validator():
    assert core.exec_function(lambda value: value * 2, 5) == 10


def test_exec_function_passes_an_integer_index_to_a_callable():
    assert core.exec_function(lambda value, index: value + index, 5, 2) == 7


def test_exec_function_evaluates_a_string_with_the_value_macro(config):
    assert core.exec_function("$ * 2", 5) == 10


def test_exec_function_evaluates_a_string_with_the_valuemapping_macro(config):
    config["valuemapping"]["factor"] = 3
    assert core.exec_function("@['factor'] * $", 5) == 15


def test_exec_function_evaluates_a_string_with_the_index_macro(config):
    assert core.exec_function("#", 5, [2]) == 2


def test_read_converter_applies_the_read_converter(config):
    fielddef = (ESP82, "B", 0x04, None, "$ + 1")
    assert core.read_converter(5, fielddef) == 6


def test_read_converter_skips_the_converter_for_raw_values(config):
    fielddef = (ESP82, "B", 0x04, None, "$ + 1")
    assert core.read_converter(5, fielddef, raw=True) == 5


def test_read_converter_hides_a_disabled_field(config):
    fielddef = (ESP82, "B", 0x04, None, False)
    assert core.read_converter(5, fielddef) is False


def test_read_converter_still_applies_the_password_converter_for_raw_values(args, config):
    args.jsonhidepw = True
    fielddef = (ESP82, "s", 0x04, None, core.passwordread)
    assert core.read_converter("secret", fielddef, raw=True) == core.HIDDEN_PASSWORD


def test_write_converter_applies_the_write_converter(config):
    fielddef = (ESP82, "B", 0x04, None, (None, "$ - 1"))
    assert core.write_converter(5, fielddef) == 4


def test_write_converter_skips_the_converter_for_raw_values(config):
    fielddef = (ESP82, "B", 0x04, None, (None, "$ - 1"))
    assert core.write_converter(5, fielddef, raw=True) == 5


def test_write_converter_keeps_a_field_without_converter(config):
    assert core.write_converter(5, (ESP82, "B", 0x04, None)) == 5


def test_cmnd_converter_uses_the_tasmota_command(config):
    assert core.cmnd_converter(5, [1], None, None, "'Cmnd {}'.format($)") == "Cmnd 5"


def test_cmnd_converter_reports_no_command_without_a_command_definition(config):
    assert core.cmnd_converter(5, [1], None, None, None) is None


def test_cmnd_converter_drops_a_hidden_password(config):
    fielddef_converter = core.passwordread
    assert core.cmnd_converter(core.HIDDEN_PASSWORD, [1], fielddef_converter, None, None) is None


def test_cmnd_converter_keeps_a_visible_password(config):
    assert core.cmnd_converter("secret", [1], core.passwordread, None, None) == "secret"
