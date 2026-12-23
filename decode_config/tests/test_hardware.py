"""Behaviour tests for the hardware model and the settings image identification."""

import pytest

from decode_config import core, settings


def test_the_all_esp_mask_is_the_union_of_the_family_masks():
    assert core.Hardware.ESP82 | core.Hardware.ESP32 == core.Hardware.ESP
    assert core.Hardware.ESP82 & core.Hardware.ESP32 == 0
    assert core.Hardware.ESP82_32ex == core.Hardware.ESP82 | core.Hardware.ESP32ex


def test_the_esp32_mask_covers_every_esp32_variant():
    variants = (
        core.Hardware.ESP32ex,
        core.Hardware.ESP32S3,
        core.Hardware.ESP32S2,
        core.Hardware.ESP32C3,
        core.Hardware.ESP32C2,
        core.Hardware.ESP32C6,
        core.Hardware.ESP32P4,
        core.Hardware.ESP32C5,
        core.Hardware.ESP32S31,
        core.Hardware.ESP32C61,
    )
    mask = 0
    for variant in variants:
        mask |= variant
    assert mask == core.Hardware.ESP32


def test_the_excluding_mask_omits_p4_and_s31():
    assert core.Hardware.ESPnP4S31 & core.Hardware.ESP32P4 == 0
    assert core.Hardware.ESPnP4S31 & core.Hardware.ESP32S31 == 0
    assert core.Hardware.ESPnP4S31 | core.Hardware.ESP32P4 | core.Hardware.ESP32S31 == core.Hardware.ESP


@pytest.mark.parametrize(
    "config_version, mask",
    [
        (0, core.Hardware.ESP82),
        (1, core.Hardware.ESP32ex),
        (2, core.Hardware.ESP32S3),
        (10, core.Hardware.ESP32C61),
    ],
)
def test_get_bitmask_maps_the_tasmota_config_version(config_version, mask):
    assert core.HARDWARE.get_bitmask(config_version) == mask


@pytest.mark.parametrize("config_version", [11, 99, None, "0"])
def test_get_bitmask_falls_back_to_all_esp(config_version):
    assert core.HARDWARE.get_bitmask(config_version) == core.Hardware.ESP


@pytest.mark.parametrize(
    "setting_hardware, index",
    [
        (core.Hardware.ESP82, "TEXTINDEX_ESP82xx"),
        (core.Hardware.ESP32ex, "TEXTINDEX_ESP32 (excl ESP32 S2-S3/C2-C6/P4)"),
        (core.Hardware.ESP82_32ex, "TEXTINDEX_ESP82xx/32 (excl ESP32 S2-S3/C2-C6/P4)"),
        (core.Hardware.ESP32S3, "TEXTINDEX_ESP32-S3"),
        (core.Hardware.ESP32, "TEXTINDEX_ESP32"),
        (core.Hardware.ESP32P4, "TEXTINDEX_ESP32-P4"),
        (core.Hardware.ESP, "TEXTINDEX_ESP82xx/32"),
    ],
)
def test_hstr_names_a_defined_hardware_mask(setting_hardware, index):
    assert core.HARDWARE.hstr(setting_hardware) == index


@pytest.mark.parametrize("setting_hardware", [core.Hardware.ESP32S2, 0, 0b1_1111_1111_1111])
def test_hstr_falls_back_to_the_last_defined_mask(setting_hardware):
    assert core.HARDWARE.hstr(setting_hardware) == "TEXTINDEX_ESP82xx/32"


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
    assert core.HARDWARE.str(config_version) == name


@pytest.mark.parametrize("config_version", [11, 99, None, "0"])
def test_str_falls_back_to_the_first_config_version(config_version):
    assert core.HARDWARE.str(config_version) == "ESP82xx"


@pytest.mark.parametrize(
    "setting_hardware, config_version, supported",
    [
        (core.Hardware.ESP82, 0, True),
        (core.Hardware.ESP, 0, True),
        (core.Hardware.ESP32, 0, False),
        (core.Hardware.ESP82, 1, False),
        (core.Hardware.ESP32ex, 1, True),
        (core.Hardware.ESP82_32ex, 1, True),
        (core.Hardware.ESP32S2, 2, False),
        (core.Hardware.ESP32S3, 2, True),
        (core.Hardware.ESP, 99, True),
    ],
)
def test_match_tests_a_setting_against_the_config_hardware(setting_hardware, config_version, supported):
    assert core.HARDWARE.match(setting_hardware, config_version) is supported


def test_get_config_info_reads_version_and_template(config):
    info = config["info"]
    assert info["version"] == 0x10010001
    assert info["template_version"] == 0x10010001
    assert info["template_size"] == 0x1000
    assert info["hardware"] == 0
    assert info["template"] is settings.SETTING_16_1_0_1


def test_get_config_info_selects_the_newest_template_not_newer_than_the_data(make_config):
    info = make_config(version=0x10000006)["info"]
    assert info["version"] == 0x10000006
    assert info["template_version"] == 0x10000005
    assert info["template_size"] == 0x1000


def test_get_config_info_reads_the_hardware_index(make_config):
    assert make_config(hardware_index=3)["info"]["hardware"] == 3


def test_get_config_info_rejects_an_unknown_hardware_index(make_config):
    with pytest.raises(SystemExit):
        make_config(hardware_index=99)


def test_get_config_info_rejects_an_unsupported_version(args):
    with pytest.raises(SystemExit):
        core.get_config_info(bytearray(0x1000))
