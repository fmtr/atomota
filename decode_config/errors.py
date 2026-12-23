"""Program exit codes and their descriptions."""

from enum import IntEnum
class ExitCode(IntEnum):
    """
    Program return codes
    """
    OK = 0
    RESTORE_SKIPPED = 1
    ARGUMENT_ERROR = 2
    FILE_NOT_FOUND = 3
    DATA_SIZE_MISMATCH = 4
    DATA_CRC_ERROR = 5
    UNSUPPORTED_VERSION = 6
    FILE_READ_ERROR = 7
    JSON_READ_ERROR = 8
    RESTORE_DATA_ERROR = 9
    DOWNLOAD_CONFIG_ERROR = 10
    UPLOAD_CONFIG_ERROR = 11
    INVALID_DATA = 12
    MODULE_NOT_FOUND = 20
    INTERNAL_ERROR = 21
    HTTP_CONNECTION_ERROR = 22
    MQTT_CONNECTION_ERROR = 23

    @staticmethod
    def str(code):
        """
        Program return string by code

        @param: code
            int number of code (ExitCode or any other int)

        @return:
            description string, empty string for unknown codes
        """
        return EXITCODE_STR.get(code, '')

EXITCODE_STR = {
    ExitCode.OK:                    'OK',
    ExitCode.RESTORE_SKIPPED:       'Restore skipped',
    ExitCode.ARGUMENT_ERROR:        'Parameter error',
    ExitCode.FILE_NOT_FOUND:        'File not found',
    ExitCode.DATA_SIZE_MISMATCH:    'Data size mismatch',
    ExitCode.DATA_CRC_ERROR:        'Data CRC error',
    ExitCode.UNSUPPORTED_VERSION:   'Unsupported version',
    ExitCode.FILE_READ_ERROR:       'File read error',
    ExitCode.JSON_READ_ERROR:       'JSON read error',
    ExitCode.RESTORE_DATA_ERROR:    'Restore data error',
    ExitCode.DOWNLOAD_CONFIG_ERROR: 'Download error',
    ExitCode.UPLOAD_CONFIG_ERROR:   'Upload error',
    ExitCode.INVALID_DATA:          'Invalid data',
    ExitCode.MODULE_NOT_FOUND:      'Module not found',
    ExitCode.INTERNAL_ERROR:        'Internal error',
    ExitCode.HTTP_CONNECTION_ERROR: 'HTTP connection error',
    ExitCode.MQTT_CONNECTION_ERROR: 'MQTT connection error'
}
