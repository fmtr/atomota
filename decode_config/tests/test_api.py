"""Behaviour tests for the decode() entry point."""

import struct

import pytest

from decode_config.api import decode
from decode_config.codec import decrypt_encrypt, get_settingcrc32
from decode_config.errors import ConfigError, ExitCode
from decode_config.options import Options


def write_image(path):
    """Write a minimal encrypted Tasmota configuration image of an ESP device."""
    size = 0x1000
    data = bytearray(size)
    struct.pack_into("<H", data, 0x002, size)
    struct.pack_into("<L", data, 0x008, 0x10010001)
    struct.pack_into("<B", data, 0xF36, 0)
    struct.pack_into("<L", data, 0xFF8, 1_700_000_000)
    struct.pack_into("<L", data, size - 4, get_settingcrc32(data))
    path.write_bytes(decrypt_encrypt(bytes(data)))


def test_decode_reads_a_configuration_file(tmp_path):
    image = tmp_path / "backup.dmp"
    write_image(image)

    config = decode(Options(source=str(image)))

    assert config["info"].version == 0x10010001
    assert config["groupmapping"]["version"] == "0x10010001"
    assert config["groupmapping"]["friendlyname"] == [""] * 8


def test_decode_adds_a_header_to_the_mapping(tmp_path):
    image = tmp_path / "backup.dmp"
    write_image(image)

    config = decode(Options(source=str(image)))

    assert config["groupmapping"]["header"]["data"]["size"] == 0x1000
    assert config["groupmapping"]["header"]["data"]["version"]["name"] == "16.1.0.1"


def test_decode_reads_a_file_url(tmp_path):
    image = tmp_path / "backup.dmp"
    write_image(image)

    config = decode(Options(source=f"file://{image}"))

    assert config["info"].version == 0x10010001


def test_decode_without_a_source_is_an_argument_error():
    with pytest.raises(ConfigError) as raised:
        decode(Options())

    assert raised.value.status is ExitCode.ARGUMENT_ERROR


def test_decode_of_a_missing_file_is_a_file_error():
    with pytest.raises(ConfigError) as raised:
        decode(Options(source="file:///no-such-backup.dmp"))

    assert raised.value.status is ExitCode.FILE_NOT_FOUND

