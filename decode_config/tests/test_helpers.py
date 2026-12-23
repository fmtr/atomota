"""Behaviour tests for the settings helper functions."""

import argparse
import struct

import pytest

from decode_config import core, state


@pytest.fixture
def args(monkeypatch):
    """Empty argument namespace replacing the module global."""
    namespace = argparse.Namespace(jsonhidepw=False)
    monkeypatch.setattr(state, "ARGS", namespace)
    return namespace


@pytest.fixture
def config(monkeypatch):
    """Empty runtime configuration replacing the module global."""
    runtime = {"valuemapping": {}, "info": core.ConfigInfo(hardware=0, version=0, template_version=0, template_size=0, template={})}
    monkeypatch.setattr(state, "CONFIG", runtime)
    return runtime


@pytest.mark.parametrize("value", [1.5, 0.0, -2.25, 255.0])
def test_float32read_keeps_values_representable_in_float32(value):
    assert core.float32read(value) == value


def test_float32read_shortens_to_the_shortest_round_trip():
    noisy = struct.unpack("<f", struct.pack("<f", 0.1))[0]
    assert noisy != 0.1
    assert core.float32read(noisy) == 0.1


def test_float32read_passes_through_values_outside_float32_range():
    assert core.float32read(1e39) == 1e39


def test_float32read_passes_through_non_finite_values():
    assert core.float32read(float("inf")) == float("inf")


def test_float32read_passes_through_non_numbers():
    assert core.float32read("text") == "text"


def test_passwordread_hides_the_value_when_requested(args):
    args.jsonhidepw = True
    assert core.passwordread("secret") == core.HIDDEN_PASSWORD


def test_passwordread_keeps_the_value_by_default(args):
    assert core.passwordread("secret") == "secret"


def test_passwordwrite_drops_the_hidden_placeholder():
    assert core.passwordwrite(core.HIDDEN_PASSWORD) is None


def test_passwordwrite_keeps_a_real_value():
    assert core.passwordwrite("secret") == "secret"


def test_safe_eval_uses_the_given_scope():
    assert core.safe_eval("x * 2 + 1", {"x": 5}) == 11


def test_safe_eval_allows_whitelisted_builtins():
    assert core.safe_eval("max(len(name), 2)", {"name": "abc"}) == 3


@pytest.mark.parametrize(
    "expression",
    ["open('file')", "__import__('os')", "eval('1')", "exec('x = 1')", "getattr(1, 'real')"],
)
def test_safe_eval_blocks_dangerous_builtins(expression):
    with pytest.raises(NameError):
        core.safe_eval(expression, {})


def test_safe_eval_does_not_leak_scope_into_the_module():
    scope = {"x": 1}
    core.safe_eval("x + 1", scope)
    assert scope == {"x": 1}


def test_pick_fields_single_name_returns_the_value():
    assert core.pick_fields("a", {"a": 1, "b": 2}) == 1


def test_pick_fields_several_names_returns_a_tuple_in_order():
    assert core.pick_fields(" b , a ", {"a": 1, "b": 2}) == (2, 1)


def test_pick_fields_unknown_name_raises():
    with pytest.raises(KeyError):
        core.pick_fields("c", {"a": 1})


def test_isscript_is_false_without_scripting(config):
    assert core.isscript("value") is False


def test_isscript_passes_the_value_with_scripting(config):
    config["valuemapping"]["scripting_used"] = 1
    assert core.isscript("value") == "value"


def test_rulesread_is_disabled_when_scripting_is_used(config):
    config["valuemapping"]["scripting_used"] = 1
    assert core.rulesread("on button1#state do power1 toggle end") is False


def test_rulesread_keeps_an_uncompressed_rule(config):
    rule = "on button1#state do power1 toggle end"
    assert core.rulesread(rule) == rule


def test_rulesread_keeps_a_truncated_marker(config):
    assert core.rulesread("\x00") == "\x00"


def test_rulesread_decompresses_a_compressed_rule(config):
    rule = "on button1#state do power1 toggle end" * 20
    config["info"].template["rules"] = (core.HARDWARE.get_bitmask(0), "512s", 0x100, None)
    config["info"].template["flag4"] = (None, {"compress_rules_cpu": 1})
    compressed = core.ruleswrite(rule)
    stored = "\x00" + bytes(compressed[1:]).hex()
    assert core.rulesread(stored) == rule


def test_ruleswrite_is_disabled_when_scripting_is_used(config):
    config["valuemapping"]["scripting_used"] = 1
    assert core.ruleswrite("rule") is False


def test_ruleswrite_empties_the_rule_field(config):
    config["info"].template["rules"] = (core.HARDWARE.get_bitmask(0), "512s", 0x100, None)
    assert core.ruleswrite("") == b"\x00\x00"


def test_ruleswrite_keeps_a_short_rule(config):
    config["info"].template["rules"] = (core.HARDWARE.get_bitmask(0), "512s", 0x100, None)
    assert core.ruleswrite("short rule") == "short rule"


def test_ruleswrite_compresses_a_long_rule_when_enabled(config):
    config["info"].template["rules"] = (core.HARDWARE.get_bitmask(0), "512s", 0x100, None)
    config["info"].template["flag4"] = (None, {"compress_rules_cpu": 1})
    rule = "on button1#state do power1 toggle end" * 20
    compressed = core.ruleswrite(rule)
    assert compressed[0] == 0
    assert compressed[1] == (len(rule) + 7) // 8
    assert len(compressed) < len(rule)


def test_ruleswrite_without_field_definition_raises(config):
    with pytest.raises(SyntaxError):
        core.ruleswrite("rule")


def test_scriptread_is_disabled_without_scripting(config):
    assert core.scriptread("print(1)") is False


def test_scriptread_keeps_an_uncompressed_script(config):
    config["valuemapping"]["scripting_used"] = 1
    assert core.scriptread("print(1)") == "print(1)"


def test_scriptwrite_is_disabled_without_scripting(config):
    assert core.scriptwrite("print(1)") is False


def test_scriptwrite_round_trips_a_compressed_script(config):
    config["valuemapping"]["scripting_used"] = 1
    config["valuemapping"]["scripting_compressed"] = 1
    config["info"].template["script"] = (core.HARDWARE.get_bitmask(0), "3072s", 0x100, None)
    script = "status 0;" * 30
    compressed = core.scriptwrite(script)
    assert len(compressed) < len(script)
    assert core.scriptread(bytes(compressed).hex()) == script


def test_scriptwrite_without_field_definition_raises(config):
    config["valuemapping"]["scripting_used"] = 1
    config["valuemapping"]["scripting_compressed"] = 1
    with pytest.raises(SyntaxError):
        core.scriptwrite("print(1)")
