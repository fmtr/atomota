"""Import and identity checks for the decode_config package."""

from enum import IntEnum

import pytest

import decode_config
from decode_config import core


def test_package_has_docstring():
    assert decode_config.__doc__


def test_core_module_is_importable():
    assert core.__name__ == "decode_config.core"


def test_exit_code_is_int_enum():
    assert issubclass(core.ExitCode, IntEnum)
    assert core.ExitCode.OK == 0


def test_exit_codes_are_unique():
    codes = [code.value for code in core.ExitCode]
    assert len(codes) == len(set(codes))


@pytest.mark.parametrize("constant", ["CONFIG_FILE_XOR", "BINARYFILE_MAGIC"])
def test_tasmota_constants_present(constant):
    assert isinstance(getattr(core, constant), int)
