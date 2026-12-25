"""Import and identity checks for the atomota package."""

from enum import IntEnum

import pytest

import atomota
from atomota import constants
from atomota.api import decode
from atomota.backuprestore import backup, restore
from atomota.errors import ConfigError, ExitCode
from atomota.logs import LogType, log
from atomota.models import Config, ConfigInfo
from atomota.options import Options


def test_package_has_docstring():
    assert atomota.__doc__


def test_package_exports_the_api():
    assert atomota.Options is Options
    assert atomota.decode is decode
    assert atomota.backup is backup
    assert atomota.restore is restore
    assert atomota.ConfigError is ConfigError
    assert atomota.ExitCode is ExitCode
    assert atomota.Config is Config
    assert atomota.ConfigInfo is ConfigInfo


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
