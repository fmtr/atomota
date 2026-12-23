"""Data models of the recognised configuration data and its JSON representation."""

from __future__ import annotations

from corio import dm
from pydantic import Field


class Version(dm.Base):
    """A Tasmota version as reported in the JSON header."""

    name: str = Field(description="Dotted version number")
    id: str = Field(description="Version number as stored in the configuration data")


class HeaderSection(dm.Base):
    """Size and checksums of one part of the configuration data."""

    version: Version | None = None
    crc: str | None = None
    crc32: str | None = None
    size: int | None = None


class HeaderData(HeaderSection):
    """The configuration data read from the device or file."""

    hardware: str | None = Field(default=None, description="ESP platform the data was written by")


class HeaderTemplate(HeaderSection):
    """The settings template the configuration data was decoded with."""


class HeaderEnvironment(dm.Base):
    """Program and platform the configuration data was decoded with."""

    platform: str = Field()
    system: str = Field()
    python: str = Field()
    script: str = Field()
    param: dict[str, object] | None = Field(default=None, description="Program options, debug output only")


class Header(dm.Base):
    """Header block describing a decoded configuration image."""

    timestamp: str = Field()
    data: HeaderData = Field()
    template: HeaderTemplate = Field()
    env: HeaderEnvironment = Field()


class ConfigInfo(dm.Base):
    """What was recognised in a decoded configuration image."""

    hardware: int = Field(description="Index of the ESP platform in Hardware.config_versions")
    version: int = Field(description="Tasmota version of the configuration data")
    template_version: int = Field(description="Tasmota version of the matching settings template")
    template_size: int = Field(description="Size of the settings data in the configuration image")
    template: object = Field(description="Settings definition of the matching template")


class Template(dm.Base):
    """A settings definition valid from one Tasmota version on."""

    version: int = Field(description="First Tasmota version using this settings definition")
    size: int = Field(description="Size of the settings data")
    settings: object = Field(description="Settings definition")
