"""Shared fixtures for the decode-config behaviour tests."""

import struct

import pytest

from decode_config import state
from decode_config.codec import get_config_info, get_settingcrc32
from decode_config.mapping import bin2mapping
from decode_config.models import Config
from decode_config.options import Options

VERSION_16_1_0_1 = 0x10010001
SIZE_16_1_0_1 = 0x1000


@pytest.fixture
def options(monkeypatch):
    """Options used by the mapping and name functions."""

    options = Options()
    monkeypatch.setattr(state, "OPTIONS", options)
    return options


@pytest.fixture
def make_config(options, monkeypatch):
    """Factory for a config holding a synthetic Tasmota settings image."""

    def make(version=VERSION_16_1_0_1, size=SIZE_16_1_0_1, hardware_index=0):
        data = bytearray(size)
        struct.pack_into("<H", data, 0x002, size)
        struct.pack_into("<L", data, 0x008, version)
        struct.pack_into("<B", data, 0xF36, hardware_index)
        struct.pack_into("<L", data, 0xFF8, 1_700_000_000)
        struct.pack_into("<L", data, size - 4, get_settingcrc32(data))
        config: Config = {
            "decode": data,
            "encode": bytes(data),
            "header": None,
            "info": get_config_info(bytes(data)),
            "valuemapping": {},
            "groupmapping": {},
        }
        config["valuemapping"] = bin2mapping(config, raw=True)
        monkeypatch.setitem(state.CONFIG, "info", config["info"])
        monkeypatch.setitem(state.CONFIG, "valuemapping", config["valuemapping"])
        return config

    return make


@pytest.fixture
def config(make_config):
    """Config of an empty 16.1.0.1 ESP82xx settings image."""
    return make_config()
