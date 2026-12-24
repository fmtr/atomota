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
    """Naming and matching of the ESP platforms of Tasmota configuration data."""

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
    masks = tuple(mask for mask, _ in config)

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

    def get_bitmask(self, config_version: int) -> Esp:
        """

        Bitmask of the platform a Tasmota config_version describes.

        """
        try:
            return self.config_versions[config_version]
        except IndexError:
            return Esp.ESP

    def hstr(self, setting_hardware: Esp) -> str:
        """

        Text pool index name of a settings hardware bitmask.

        """
        try:
            description = self.config[self.masks.index(setting_hardware)][1]
        except ValueError:
            description = self.config[-1][1]

        return f"TEXTINDEX_{description}"

    def str(self, config_version: int) -> str:
        """

        Name of the platform a Tasmota config_version describes.

        """
        try:
            return self.config_versions_str[config_version]
        except IndexError:
            return self.config_versions_str[0]

    def match(self, setting_hardware: Esp, config_version: int) -> bool:
        """

        Whether a setting exists on the platform of the configuration data.

        """
        return (setting_hardware & self.get_bitmask(config_version)) != 0


HARDWARE = Hardware()
