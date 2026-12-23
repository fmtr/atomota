"""ESP platform bit masks and Tasmota config_version mapping."""

from enum import IntFlag


class Esp(IntFlag):
    """Bit mask of the ESP platforms a setting is valid for."""

    ESP82 = 0b00000000001           # All ESP82xx
    ESP32ex = 0b00000000010         # ESP32 excluding S2-S3/C2-C6/P4
    ESP82_32ex = 0b00000000011      # ESP82xx + ESP32 excluding ESP32 S2-S3/C2-C6/P4
    ESP32S3 = 0b00000000100
    ESP32S2 = 0b00000001000
    ESP32C3 = 0b00000010000
    ESP32C2 = 0b00000100000
    ESP32C6 = 0b00001000000
    ESP32P4 = 0b00010000000
    ESP32C5 = 0b00100000000
    ESP32S31 = 0b01000000000
    ESP32C61 = 0b10000000000
    ESP32P4S31 = 0b01010000000      # ESP32-P4 and ESP32-S31 (Domoticz in filesystem)
    ESPnP4S31 = 0b10101111111       # All ESP excluding ESP32-P4 and ESP32-S31
    ESP32 = 0b11111111110           # All ESP32
    ESP = 0b11111111111             # All ESP


class Hardware:
    """ESPxx configuration data hardware class."""

    # Hardware bitmask and description
    config = (
        (Esp.ESP82,         "ESP82xx"),
        (Esp.ESP32ex,       "ESP32 (excl ESP32 S2-S3/C2-C6/P4)"),
        (Esp.ESP82_32ex,    "ESP82xx/32 (excl ESP32 S2-S3/C2-C6/P4)"),
        (Esp.ESP32S3,       "ESP32-S3"),
        (Esp.ESP32,         "ESP32"),
        (Esp.ESP32P4,       "ESP32-P4"),
        (Esp.ESP,           "ESP82xx/32"),
    )

    # Tasmota config_version values
    # Must match the number and order for Settings->config_version in Tasmota settings.ino
    config_versions = (
        Esp.ESP82,
        Esp.ESP32ex,
        Esp.ESP32S3,
        Esp.ESP32S2,
        Esp.ESP32C3,
        Esp.ESP32C2,
        Esp.ESP32C6,
        Esp.ESP32P4,
        Esp.ESP32C5,
        Esp.ESP32S31,
        Esp.ESP32C61,
    )
    config_versions_str = (
        "ESP82xx",
        "ESP32 (not S2/S3/C2/C5/C6/P4)",
        "ESP32-S3",
        "ESP32-S2",
        "ESP32-C3",
        "ESP32-C2",
        "ESP32-C6",
        "ESP32-P4",
        "ESP32-C5",
        "ESP32-S31",
        "ESP32-C61",
    )

    def get_bitmask(self, config_version):
        """
        Get hardware bitmask based on Tasmota config_version
        """
        try:
            return self.config_versions[config_version]
        except (IndexError, KeyError, TypeError):
            return Esp.ESP

    def hstr(self, setting_hardware):
        """
        Create an dict index string based on hardware

        @param setting_hardware:
            hardware definition value from setting

        @return:
            dict index string
        """
        try:
            return 'TEXTINDEX_'+self.config[[hw[0] for hw in self.config].index(setting_hardware)][1]
        except (ValueError, IndexError):
            return 'TEXTINDEX_'+self.config[len(self.config)-1][1]

    def str(self, config_version):
        """
        Create hardware string

        @param config_version:
            config_version value from Tasmota configuration

        @return:
            hardware string
        """
        try:
            return self.config_versions_str[config_version]
        except (IndexError, KeyError, TypeError):
            return self.config_versions_str[0]

    def match(self, setting_hardware, config_version):
        """
        Test match of setting hardware with config data from Tasmota

        @param setting_hardware:
            hardware definition value from setting

        @param config_version:
            config_version vvalue from Tasmota configuration

        @return:
            True if setting hardware matchs Tasmota configuration data
        """
        return (setting_hardware & self.get_bitmask(config_version)) != 0


HARDWARE = Hardware()
