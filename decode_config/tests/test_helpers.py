"""Behaviour tests for the settings helper functions."""

import argparse
import struct

import pytest

from decode_config import models, state
from decode_config.constants import HIDDEN_PASSWORD
from decode_config.converters import isscript, rulesread, ruleswrite, scriptread, scriptwrite
from decode_config.hardware import HARDWARE
from decode_config.helpers import float32read, passwordread, passwordwrite, safe_eval
from decode_config.tests.support import fielddef


@pytest.fixture
def args(monkeypatch):
    """Empty argument namespace replacing the module global."""
    namespace = argparse.Namespace(jsonhidepw=False)
    monkeypatch.setattr(state, "ARGS", namespace)
    return namespace


@pytest.fixture
def config(monkeypatch):
    """Empty runtime configuration replacing the module global."""
    info = models.ConfigInfo(hardware=0, version=0, template_version=0, template_size=0, template={}, textpools={})
    runtime = {"valuemapping": {}, "info": info}
    monkeypatch.setattr(state, "CONFIG", runtime)
    return runtime


@pytest.mark.parametrize("value", [1.5, 0.0, -2.25, 255.0])
def test_float32read_keeps_values_representable_in_float32(value):
    assert float32read(value) == value


def test_float32read_shortens_to_the_shortest_round_trip():
    noisy = struct.unpack("<f", struct.pack("<f", 0.1))[0]
    assert noisy != 0.1
    assert float32read(noisy) == 0.1


def test_float32read_passes_through_values_outside_float32_range():
    assert float32read(1e39) == 1e39


def test_float32read_passes_through_non_finite_values():
    assert float32read(float("inf")) == float("inf")


def test_float32read_passes_through_non_numbers():
    assert float32read("text") == "text"


def test_passwordread_hides_the_value_when_requested(args):
    args.jsonhidepw = True
    assert passwordread("secret") == HIDDEN_PASSWORD


def test_passwordread_keeps_the_value_by_default(args):
    assert passwordread("secret") == "secret"


def test_passwordwrite_drops_the_hidden_placeholder():
    assert passwordwrite(HIDDEN_PASSWORD) is None


def test_passwordwrite_keeps_a_real_value():
    assert passwordwrite("secret") == "secret"


def test_safe_eval_uses_the_given_scope():
    assert safe_eval("x * 2 + 1", {"x": 5}) == 11


def test_safe_eval_allows_whitelisted_builtins():
    assert safe_eval("max(len(name), 2)", {"name": "abc"}) == 3


@pytest.mark.parametrize(
    "expression",
    ["open('file')", "__import__('os')", "eval('1')", "exec('x = 1')", "getattr(1, 'real')"],
)
def test_safe_eval_blocks_dangerous_builtins(expression):
    with pytest.raises(NameError):
        safe_eval(expression, {})


def test_safe_eval_does_not_leak_scope_into_the_module():
    scope = {"x": 1}
    safe_eval("x + 1", scope)
    assert scope == {"x": 1}


def test_isscript_is_false_without_scripting(config):
    assert isscript("value") is False


def test_isscript_passes_the_value_with_scripting(config):
    config["valuemapping"]["scripting_used"] = 1
    assert isscript("value") == "value"


def test_rulesread_is_disabled_when_scripting_is_used(config):
    config["valuemapping"]["scripting_used"] = 1
    assert rulesread("on button1#state do power1 toggle end") is False


def test_rulesread_keeps_an_uncompressed_rule(config):
    rule = "on button1#state do power1 toggle end"
    assert rulesread(rule) == rule


def test_rulesread_keeps_a_truncated_marker(config):
    assert rulesread("\x00") == "\x00"


def test_rulesread_decompresses_a_compressed_rule(config):
    rule = "on button1#state do power1 toggle end" * 20
    config["info"].template["rules"] = fielddef(HARDWARE.get_bitmask(0), "512s", 0x100, None)
    config["info"].template["flag4"] = fielddef(0, {"compress_rules_cpu": (HARDWARE.get_bitmask(0), "B", 0, None)}, 0, None)
    compressed = ruleswrite(rule)
    stored = "\x00" + bytes(compressed[1:]).hex()
    assert rulesread(stored) == rule


def test_ruleswrite_is_disabled_when_scripting_is_used(config):
    config["valuemapping"]["scripting_used"] = 1
    assert ruleswrite("rule") is False


def test_ruleswrite_empties_the_rule_field(config):
    config["info"].template["rules"] = fielddef(HARDWARE.get_bitmask(0), "512s", 0x100, None)
    assert ruleswrite("") == b"\x00\x00"


def test_ruleswrite_keeps_a_short_rule(config):
    config["info"].template["rules"] = fielddef(HARDWARE.get_bitmask(0), "512s", 0x100, None)
    assert ruleswrite("short rule") == "short rule"


def test_ruleswrite_compresses_a_long_rule_when_enabled(config):
    config["info"].template["rules"] = fielddef(HARDWARE.get_bitmask(0), "512s", 0x100, None)
    config["info"].template["flag4"] = fielddef(0, {"compress_rules_cpu": (HARDWARE.get_bitmask(0), "B", 0, None)}, 0, None)
    rule = "on button1#state do power1 toggle end" * 20
    compressed = ruleswrite(rule)
    assert compressed[0] == 0
    assert compressed[1] == (len(rule) + 7) // 8
    assert len(compressed) < len(rule)


def test_ruleswrite_without_field_definition_raises(config):
    with pytest.raises(SyntaxError):
        ruleswrite("rule")


def test_scriptread_is_disabled_without_scripting(config):
    assert scriptread("print(1)") is False


def test_scriptread_keeps_an_uncompressed_script(config):
    config["valuemapping"]["scripting_used"] = 1
    assert scriptread("print(1)") == "print(1)"


def test_scriptwrite_is_disabled_without_scripting(config):
    assert scriptwrite("print(1)") is False


def test_scriptwrite_round_trips_a_compressed_script(config):
    config["valuemapping"]["scripting_used"] = 1
    config["valuemapping"]["scripting_compressed"] = 1
    config["info"].template["script"] = fielddef(HARDWARE.get_bitmask(0), "3072s", 0x100, None)
    script = "status 0;" * 30
    compressed = scriptwrite(script)
    assert len(compressed) < len(script)
    assert scriptread(bytes(compressed).hex()) == script


def test_scriptwrite_without_field_definition_raises(config):
    config["valuemapping"]["scripting_used"] = 1
    config["valuemapping"]["scripting_compressed"] = 1
    with pytest.raises(SyntaxError):
        scriptwrite("print(1)")
