"""Behaviour tests for the hardware model and the settings image identification."""

import pytest

from decode_config import settings
from decode_config.codec import get_config_info
from decode_config.constants import SETTINGVAR
from decode_config.errors import ConfigError
from decode_config.hardware import HARDWARE, Esp


def test_the_all_esp_mask_is_the_union_of_the_family_masks():
    assert Esp.ESP82 | Esp.ESP32 == Esp.ESP
    assert Esp.ESP82 & Esp.ESP32 == 0
    assert Esp.ESP82_32ex == Esp.ESP82 | Esp.ESP32ex


def test_the_esp32_mask_covers_every_esp32_variant():
    variants = (
        Esp.ESP32ex,
        Esp.ESP32S3,
        Esp.ESP32S2,
        Esp.ESP32C3,
        Esp.ESP32C2,
        Esp.ESP32C6,
        Esp.ESP32P4,
        Esp.ESP32C5,
        Esp.ESP32S31,
        Esp.ESP32C61,
    )
    mask = 0
    for variant in variants:
        mask |= variant
    assert mask == Esp.ESP32


def test_the_excluding_mask_omits_p4_and_s31():
    assert Esp.ESPnP4S31 & Esp.ESP32P4 == 0
    assert Esp.ESPnP4S31 & Esp.ESP32S31 == 0
    assert Esp.ESPnP4S31 | Esp.ESP32P4 | Esp.ESP32S31 == Esp.ESP


@pytest.mark.parametrize(
    "config_version, mask",
    [
        (0, Esp.ESP82),
        (1, Esp.ESP32ex),
        (2, Esp.ESP32S3),
        (10, Esp.ESP32C61),
    ],
)
def test_get_bitmask_maps_the_tasmota_config_version(config_version, mask):
    assert HARDWARE.get_bitmask(config_version) == mask


@pytest.mark.parametrize("config_version", [11, 99, None, "0"])
def test_get_bitmask_falls_back_to_all_esp(config_version):
    assert HARDWARE.get_bitmask(config_version) == Esp.ESP


@pytest.mark.parametrize(
    "setting_hardware, index",
    [
        (Esp.ESP82, "TEXTINDEX_ESP82xx"),
        (Esp.ESP32ex, "TEXTINDEX_ESP32 (excl ESP32 S2-S3/C2-C6/P4)"),
        (Esp.ESP82_32ex, "TEXTINDEX_ESP82xx/32 (excl ESP32 S2-S3/C2-C6/P4)"),
        (Esp.ESP32S3, "TEXTINDEX_ESP32-S3"),
        (Esp.ESP32, "TEXTINDEX_ESP32"),
        (Esp.ESP32P4, "TEXTINDEX_ESP32-P4"),
        (Esp.ESP, "TEXTINDEX_ESP82xx/32"),
    ],
)
def test_hstr_names_a_defined_hardware_mask(setting_hardware, index):
    assert HARDWARE.hstr(setting_hardware) == index


@pytest.mark.parametrize("setting_hardware", [Esp.ESP32S2, 0, 0b1_1111_1111_1111])
def test_hstr_falls_back_to_the_last_defined_mask(setting_hardware):
    assert HARDWARE.hstr(setting_hardware) == "TEXTINDEX_ESP82xx/32"


@pytest.mark.parametrize(
    "config_version, name",
    [
        (0, "ESP82xx"),
        (1, "ESP32 (not S2/S3/C2/C5/C6/P4)"),
        (2, "ESP32-S3"),
        (10, "ESP32-C61"),
    ],
)
def test_str_names_the_tasmota_config_version(config_version, name):
    assert HARDWARE.str(config_version) == name


@pytest.mark.parametrize("config_version", [11, 99, None, "0"])
def test_str_falls_back_to_the_first_config_version(config_version):
    assert HARDWARE.str(config_version) == "ESP82xx"


@pytest.mark.parametrize(
    "setting_hardware, config_version, supported",
    [
        (Esp.ESP82, 0, True),
        (Esp.ESP, 0, True),
        (Esp.ESP32, 0, False),
        (Esp.ESP82, 1, False),
        (Esp.ESP32ex, 1, True),
        (Esp.ESP82_32ex, 1, True),
        (Esp.ESP32S2, 2, False),
        (Esp.ESP32S3, 2, True),
        (Esp.ESP, 99, True),
    ],
)
def test_match_tests_a_setting_against_the_config_hardware(setting_hardware, config_version, supported):
    assert HARDWARE.match(setting_hardware, config_version) is supported


def test_get_config_info_reads_version_and_template(config):
    info = config["info"]
    assert info.version == 0x10010001
    assert info.template_version == 0x10010001
    assert info.template_size == 0x1000
    assert info.hardware == 0
    assert info.template.keys() == settings.SETTING_16_1_0_1.keys() - {SETTINGVAR}
    assert "SET_MAX" in info.textpools["TEXTINDEX_ESP82xx"]


def test_get_config_info_selects_the_newest_template_not_newer_than_the_data(make_config):
    info = make_config(version=0x10000006)["info"]
    assert info.version == 0x10000006
    assert info.template_version == 0x10000005
    assert info.template_size == 0x1000


def test_get_config_info_reads_the_hardware_index(make_config):
    assert make_config(hardware_index=3)["info"].hardware == 3


def test_get_config_info_rejects_an_unknown_hardware_index(make_config):
    with pytest.raises(ConfigError):
        make_config(hardware_index=99)


def test_get_config_info_rejects_an_unsupported_version(args):
    with pytest.raises(ConfigError):
        get_config_info(bytearray(0x1000))
