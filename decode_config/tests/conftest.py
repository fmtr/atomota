"""Shared fixtures for the decode-config behaviour tests."""

import argparse
import struct

import pytest

from decode_config import state
from decode_config.codec import get_config_info, get_settingcrc32
from decode_config.mapping import bin2mapping

VERSION_16_1_0_1 = 0x10010001
SIZE_16_1_0_1 = 0x1000


@pytest.fixture
def args(monkeypatch):
    """Argument namespace with the options read by the mapping functions."""
    namespace = argparse.Namespace(
        debug=False,
        extension=True,
        filesource=None,
        filter=None,
        fulltopic=None,
        httpsource=None,
        ignorewarning=True,
        jsonhidepw=False,
        jsonindent=-1,
        mqttsource=None,
        password=None,
        port=None,
        username=None,
        verbose=False,
        version=None,
    )
    monkeypatch.setattr(state, "ARGS", namespace)
    return namespace


@pytest.fixture
def make_config(args, monkeypatch):
    """Factory for a config dict holding a synthetic Tasmota settings image."""

    def make(version=VERSION_16_1_0_1, size=SIZE_16_1_0_1, hardware_index=0):
        data = bytearray(size)
        struct.pack_into("<H", data, 0x002, size)
        struct.pack_into("<L", data, 0x008, version)
        struct.pack_into("<B", data, 0xF36, hardware_index)
        struct.pack_into("<L", data, 0xFF8, 1_700_000_000)
        struct.pack_into("<L", data, size - 4, get_settingcrc32(data))
        config = {
            "decode": data,
            "encode": bytes(data),
            "info": get_config_info(bytes(data)),
        }
        monkeypatch.setitem(state.CONFIG, "info", config["info"])
        monkeypatch.setitem(state.CONFIG, "valuemapping", bin2mapping(config, raw=True))
        return config

    return make


@pytest.fixture
def config(make_config):
    """Config dict of an empty 16.1.0.1 ESP82xx settings image."""
    return make_config()
