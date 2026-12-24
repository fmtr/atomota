"""Behaviour tests for the settings image to mapping conversions."""

import pytest

from decode_config import state
from decode_config.codec import get_config_info, get_settingcrc, get_settingcrc32
from decode_config.errors import ExitCode
from decode_config.fields import get_field, set_field
from decode_config.hardware import Esp
from decode_config.mapping import bin2mapping, mapping2bin, mapping2cmnd
from decode_config.tests.support import fielddef

PLAIN_FIELD = fielddef(Esp.ESP, "<H", 0x100, (None, None, ("Control", None)))
ESP32_FIELD = fielddef(Esp.ESP32, "<H", 0x100, (None, None, ("Control", None)))
INTERNAL_FIELD = fielddef(Esp.ESP, "<H", 0x100, (None, None, ("Internal", None)))


def test_get_field_reads_a_value_from_the_image(config):
    assert get_field(config["decode"], 0, "value", PLAIN_FIELD) == 0


def test_get_field_skips_a_field_of_unsupported_hardware(config):
    assert get_field(config["decode"], 0, "value", ESP32_FIELD) is None
    assert get_field(config["decode"], 1, "value", ESP32_FIELD) == 0


def test_get_field_skips_a_filtered_group(args, config):
    args.filter = ["Control"]
    assert get_field(config["decode"], 0, "value", INTERNAL_FIELD) is None
    assert get_field(config["decode"], 0, "value", INTERNAL_FIELD, ignoregroup=True) == 0


def test_set_field_writes_a_value(config):
    written = set_field(bytearray(config["decode"]), 0, "value", PLAIN_FIELD, 0x1234)
    assert get_field(written, 0, "value", PLAIN_FIELD) == 0x1234


def test_set_field_keeps_the_image_for_a_value_failing_the_validator(config, monkeypatch):
    monkeypatch.setattr(state, "EXIT_CODE", ExitCode.OK)
    validated = fielddef(Esp.ESP, "<H", 0x100, (None, "0 <= $ <= 300", ("Control", None)))
    written = set_field(bytearray(config["decode"]), 0, "value", validated, 500)
    assert bytes(written) == config["encode"]
    assert state.EXIT_CODE == ExitCode.RESTORE_DATA_ERROR


def test_bin2mapping_describes_the_image_in_a_header(config):
    header = bin2mapping(config, raw=True)["header"]
    assert header["data"]["size"] == 0x1000
    assert header["data"]["crc"] == hex(get_settingcrc(config["decode"]))
    assert header["data"]["crc32"] == hex(get_settingcrc32(config["decode"]))
    assert header["data"]["version"] == {"name": "16.1.0.1", "id": "0x10010001"}
    assert header["data"]["hardware"] == "ESP82xx"
    assert header["template"]["version"] == {"name": "16.1.0.1", "id": "0x10010001"}
    assert header["template"]["size"] == 0x1000
    assert header["timestamp"] == "2023-11-14 22:13:20"


def test_bin2mapping_without_raw_drops_the_empty_values(config):
    raw = bin2mapping(config, raw=True)
    mapping = bin2mapping(config, raw=False)
    assert set(mapping) < set(raw)
    assert not [key for key, value in mapping.items() if isinstance(value, (dict, list)) and len(value) == 0]


def test_bin2mapping_keeps_the_image_unchanged_when_nothing_changes(config):
    written = mapping2bin(config, bin2mapping(config, raw=False))
    assert bytes(written) == config["encode"]


def test_mapping2bin_ignores_the_header(config, monkeypatch):
    monkeypatch.setattr(state, "EXIT_CODE", ExitCode.OK)
    written = mapping2bin(config, {"header": {"data": {"size": 1}}})
    assert bytes(written) == config["encode"]
    assert state.EXIT_CODE == ExitCode.OK


def test_mapping2bin_skips_a_name_that_the_template_does_not_know(config, monkeypatch):
    monkeypatch.setattr(state, "EXIT_CODE", ExitCode.OK)
    mapping = bin2mapping(config, raw=False)
    mapping["no_such_setting"] = 5
    written = mapping2bin(config, mapping)
    assert bytes(written) == config["encode"]
    assert state.EXIT_CODE == ExitCode.RESTORE_DATA_ERROR


def test_mapping2bin_writes_changed_values(config):
    mapping = bin2mapping(config, raw=False)
    mapping["blinktime"] = 150
    mapping["sleep"] = 4
    mapping["mqtt_port"] = 1883
    mapping["power"] = {f"power{index}": value for index, value in enumerate([1, 0, 0, 0, 0, 0, 0, 0], start=1)}

    written = mapping2bin(config, mapping)
    restored = bin2mapping(
        {"decode": written, "encode": bytes(written), "info": get_config_info(bytes(written))},
        raw=False,
    )

    assert restored["blinktime"] == 150
    assert restored["sleep"] == 4
    assert restored["mqtt_port"] == 1883
    assert restored["power"]["power1"] == 1
    assert restored["header"]["template"]["crc32"] == hex(get_settingcrc32(written))


def test_mapping2cmnd_groups_the_commands(config):
    cmnds = mapping2cmnd(
        {
            "info": config["info"],
            "groupmapping": {
                "blinktime": 150,
                "power": {"power1": 1},
                "sleep": 4,
                "mqtt_port": 1883,
            },
        }
    )
    assert cmnds == {
        "Control": ["BlinkTime 150", "Power1 1"],
        "Management": ["Sleep 4"],
        "Mqtt": ["MqttPort 1883"],
    }


def test_mapping2cmnd_skips_a_name_that_the_template_does_not_know(config, monkeypatch):
    monkeypatch.setattr(state, "EXIT_CODE", ExitCode.OK)
    cmnds = mapping2cmnd({"info": config["info"], "groupmapping": {"no_such_setting": 5}})
    assert cmnds == {}
    assert state.EXIT_CODE == ExitCode.RESTORE_DATA_ERROR
