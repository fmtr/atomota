"""The error raised by the API and the kinds of failure it reports."""

from __future__ import annotations

from enum import IntEnum


class ExitCode(IntEnum):
    """Kind of failure reported by a `ConfigError`, with its human readable description."""

    ARGUMENT_ERROR = 2, "Parameter error"
    FILE_NOT_FOUND = 3, "File not found"
    DATA_SIZE_MISMATCH = 4, "Data size mismatch"
    DATA_CRC_ERROR = 5, "Data CRC error"
    UNSUPPORTED_VERSION = 6, "Unsupported version"
    FILE_READ_ERROR = 7, "File read error"
    JSON_READ_ERROR = 8, "JSON read error"
    RESTORE_DATA_ERROR = 9, "Restore data error"
    DOWNLOAD_CONFIG_ERROR = 10, "Download error"
    UPLOAD_CONFIG_ERROR = 11, "Upload error"
    INVALID_DATA = 12, "Invalid data"
    INTERNAL_ERROR = 21, "Internal error"
    HTTP_CONNECTION_ERROR = 22, "HTTP connection error"
    MQTT_CONNECTION_ERROR = 23, "MQTT connection error"

    def __new__(cls, value: int, description: str) -> ExitCode:
        """Keep the value of the member the plain number, the description an extra attribute."""

        code = int.__new__(cls, value)
        code._value_ = value
        code.description = description
        return code


class ConfigError(Exception):
    """

    A Tasmota configuration source or restore data that cannot be processed.

    """

    def __init__(self, status: ExitCode, message: str) -> None:
        self.status = status
        self.message = message
        super().__init__(f"#{status:d} {status.description} - {message}")
