"""Import and identity checks for the decode_config package."""

from enum import IntEnum

import pytest

import decode_config
from decode_config import constants
from decode_config.api import decode
from decode_config.backuprestore import backup, restore
from decode_config.errors import ConfigError, ExitCode
from decode_config.logs import LogType, log
from decode_config.models import Config, ConfigInfo
from decode_config.options import Options


def test_package_has_docstring():
    assert decode_config.__doc__


def test_package_exports_the_api():
    assert decode_config.Options is Options
    assert decode_config.decode is decode
    assert decode_config.backup is backup
    assert decode_config.restore is restore
    assert decode_config.ConfigError is ConfigError
    assert decode_config.ExitCode is ExitCode
    assert decode_config.Config is Config
    assert decode_config.ConfigInfo is ConfigInfo


def test_exit_code_is_int_enum():
    assert issubclass(ExitCode, IntEnum)
    assert ExitCode.ARGUMENT_ERROR == 2


def test_config_error_reports_the_exit_code_and_reason():
    error = ConfigError(ExitCode.FILE_NOT_FOUND, "'backup.dmp' not found")
    assert error.status is ExitCode.FILE_NOT_FOUND
    assert error.message == "'backup.dmp' not found"
    assert str(error) == "#3 File not found - 'backup.dmp' not found"


def test_exit_codes_are_unique():
    codes = [code.value for code in ExitCode]
    assert len(codes) == len(set(codes))


@pytest.mark.parametrize("code", list(ExitCode))
def test_every_exit_code_has_a_description(code):
    assert code.description


def test_exit_code_keeps_a_plain_number_value():
    assert ExitCode.ARGUMENT_ERROR.value == 2
    assert ExitCode(23) is ExitCode.MQTT_CONNECTION_ERROR
    assert f"#{ExitCode.FILE_NOT_FOUND:d}" == "#3"


@pytest.mark.parametrize("log_type", ["INFO", "WARNING"])
def test_log_types_are_plain_strings(log_type):
    assert LogType(log_type) == log_type


def test_log_writes_a_prefixed_message_to_stderr(capsys):
    log("plain")
    log("careful", type_=LogType.WARNING)
    assert capsys.readouterr().err == "plain\nWARNING: careful\n"


@pytest.mark.parametrize("constant", ["CONFIG_FILE_XOR", "BINARYFILE_MAGIC"])
def test_tasmota_constants_present(constant):
    assert isinstance(getattr(constants, constant), int)
