"""Behaviour tests for the config data codec and version helpers."""

import struct
import zlib

import pytest

from decode_config.codec import config_has_settings_header, config_settings_size, decrypt_encrypt, get_cfgcrc32, get_settingcrc, get_settingcrc32, get_templatesizes
from decode_config.constants import STR_CODING, TASM_FILE_SETTINGS
from decode_config.fielddef import bitsread
from decode_config.settings import SETTINGS, check_setting_definition


SETTINGS_MARKER = TASM_FILE_SETTINGS.encode(STR_CODING)


@pytest.mark.parametrize("has_header", [False, True])
@pytest.mark.parametrize("data", [b"", b"\x00\x01", bytes(range(64)), bytes([0xFF] * 4096)])
def test_decrypt_encrypt_is_its_own_inverse(data, has_header):
    once = decrypt_encrypt(data, has_header)
    twice = decrypt_encrypt(once, has_header)
    assert bytes(twice) == data


def test_decrypt_encrypt_keeps_the_first_two_bytes_untouched():
    data = bytes(range(32))
    result = decrypt_encrypt(data)
    assert bytes(result[:2]) == data[:2]
    assert bytes(result[2:]) != data[2:]


def test_decrypt_encrypt_shifts_the_key_stream_with_a_header():
    data = bytes(range(32))
    assert bytes(decrypt_encrypt(data, True)) != bytes(decrypt_encrypt(data, False))


def test_get_settingcrc32_matches_a_crc32_without_the_zlib_initial_value():
    data = bytes(range(100))
    assert get_settingcrc32(data) == zlib.crc32(data[:-4], 0xFFFFFFFF)


def test_get_cfgcrc32_matches_a_crc32_without_the_zlib_initial_value():
    data = b"driver settings"
    assert get_cfgcrc32(data) == zlib.crc32(data, 0xFFFFFFFF)


def test_get_cfgcrc32_of_empty_data_is_the_empty_crc():
    assert get_cfgcrc32(b"") == 0xFFFFFFFF


@pytest.mark.parametrize(
    "value, pos, bits, expected",
    [
        (0b1010, 0, 1, 0),
        (0b1010, 1, 1, 1),
        (0b1010, 1, 2, 0b01),
        (0b1010, 4, 1, 0),
        (0b1010, -1, 1, 0),
        (0b1010, -1, 4, 0b0100),
        (0b1111, 0, 0, 0b1111),
        (0b1111, 2, 0, 0b11),
        ("0x10", 4, 4, 1),
        (7.9, 0, 3, 7),
    ],
)
def test_bitsread_extracts_the_requested_bits(value, pos, bits, expected):
    assert bitsread(value, pos, bits) == expected


def test_bitsread_defaults_to_the_lowest_bit():
    assert bitsread(0b11) == 1
    assert bitsread(0b10) == 0


@pytest.mark.parametrize(
    "data, expected",
    [
        (SETTINGS_MARKER, True),
        (bytearray(SETTINGS_MARKER), True),
        (b"\x00" * 32, False),
        (b"short", False),
        ("text", False),
        (None, False),
    ],
)
def test_config_has_settings_header_detects_the_appended_files_marker(data, expected):
    assert config_has_settings_header(data) is expected


def test_config_settings_size_subtracts_the_header_from_the_stored_size():
    header = bytearray(16)
    struct.pack_into("<H", header, 14, 4112)
    assert config_settings_size({"encode": bytes(header)}) == 4096


def test_get_templatesizes_returns_every_template_size_once():
    sizes = get_templatesizes()
    assert sorted(sizes) == sorted({template.size for template in SETTINGS})
    assert all(size > 0 for size in sizes)


def test_check_setting_definition_accepts_the_shipped_settings_history():
    assert check_setting_definition() is True


def test_get_settingcrc_sums_the_weighted_bytes(config):
    data = config["encode"]
    expected = sum(byte * (index + 1) for index, byte in enumerate(data[:0x1000]) if index not in (14, 15)) & 0xFFFF
    assert get_settingcrc(data) == expected


def test_get_settingcrc_skips_the_crc_bytes_14_and_15(config):
    data = bytearray(config["encode"])
    data[14] = data[15] = 0xFF
    assert get_settingcrc(data) == get_settingcrc(config["encode"])


def test_get_settingcrc32_skips_the_last_four_bytes(config):
    data = bytearray(config["encode"])
    data[-4:] = b"\xff\xff\xff\xff"
    assert get_settingcrc32(data) == get_settingcrc32(config["encode"])
