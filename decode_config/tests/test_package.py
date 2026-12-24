"""Import and identity checks for the decode_config package."""

from enum import IntEnum

import pytest

import decode_config
from decode_config import constants
from decode_config.api import decode
from decode_config.backuprestore import backup, restore
from decode_config.errors import ExitCode
from decode_config.logs import LogType
from decode_config.options import Options


def test_package_has_docstring():
    assert decode_config.__doc__


def test_package_exports_the_api():
    assert decode_config.Options is Options
    assert decode_config.decode is decode
    assert decode_config.backup is backup
    assert decode_config.restore is restore


def test_exit_code_is_int_enum():
    assert issubclass(ExitCode, IntEnum)
    assert ExitCode.OK == 0


def test_exit_codes_are_unique():
    codes = [code.value for code in ExitCode]
    assert len(codes) == len(set(codes))


@pytest.mark.parametrize("code", list(ExitCode))
def test_every_exit_code_has_a_message(code):
    assert code.message


@pytest.mark.parametrize("log_type", ["INFO", "WARNING", "ERROR"])
def test_log_types_are_plain_strings(log_type):
    assert LogType(log_type) == log_type


@pytest.mark.parametrize("constant", ["CONFIG_FILE_XOR", "BINARYFILE_MAGIC"])
def test_tasmota_constants_present(constant):
    assert isinstance(getattr(constants, constant), int)
