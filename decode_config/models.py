"""Data models of the recognised configuration data and its JSON representation."""

from __future__ import annotations

from collections.abc import Callable
from functools import cached_property
from typing import TypedDict

from corio import dm
from pydantic import ConfigDict, Field, model_validator

from decode_config import state
from decode_config.constants import SETTINGVAR
from decode_config.hardware import HARDWARE

Converter = str | Callable[..., object] | bool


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


class FieldAddress(dm.Base):
    """Where a setting value is stored in the settings data."""

    base: int = Field(description="Offset of the value within the settings data")
    bits: int = Field(default=0, description="Width of the value in bits, zero when it fills its format")
    bitshift: int = Field(default=0, description="Bit offset of the value within its storage unit")
    strname: str | None = Field(default=None, description="Name of the text pool entry holding this string")

    @model_validator(mode="before")
    @classmethod
    def parse_address(cls, address):
        """

        Read the plain offset, bit addressing and text pool forms of an address definition.

        """

        if isinstance(address, FieldAddress):
            return address
        if isinstance(address, int):
            return {"base": address}
        if isinstance(address, dict):
            return address
        if not isinstance(address, (tuple, list)):
            raise ValueError(f"<addrdef> {address} is not a sequence")
        if len(address) == 3:
            base, bits, bitshift = address
            return {"base": base, "bits": bits, "bitshift": bitshift}
        if len(address) == 2:
            base, strname = address
            return {"base": base, "strname": strname}
        raise ValueError(f"<addrdef> {address} has {len(address)} items")


class FieldCommand(dm.Base):
    """Tasmota command that writes a setting value."""

    group: str | None = Field(default=None, description="Group the setting is filtered by")
    tasmota: str | list[str] | None = Field(default=None, description="Command name or names accepted by Tasmota")

    @model_validator(mode="before")
    @classmethod
    def parse_command(cls, command):
        """

        Read a (group, command) pair of a data definition.

        """

        if isinstance(command, FieldCommand):
            return command
        if isinstance(command, tuple):
            if len(command) != 2:
                raise ValueError(f"<cmd> {command} has {len(command)} items")
            group, tasmota = command
            return {"group": group, "tasmota": tasmota}
        return command


class FieldData(dm.Base):
    """Shape, validation and command of a setting value."""

    array: list[int] | None = Field(default=None, description="Element count and element size of an array setting")
    validator: str | None = Field(default=None, description="Expression a written value has to satisfy")
    command: FieldCommand | None = Field(default=None)

    @model_validator(mode="before")
    @classmethod
    def parse_data(cls, data):
        """

        Read the array, validator and command items of a data definition.

        """

        if isinstance(data, FieldData):
            return data
        if data is None:
            return {}
        if isinstance(data, dict):
            return data
        if isinstance(data, tuple):
            if len(data) not in (2, 3):
                raise ValueError(f"<datadef> {data} has {len(data)} items")
            array, validator, *command = data
        else:
            array, validator, command = data, None, []
        if isinstance(array, int):
            array = [array]
        return {"array": array, "validator": validator, "command": command[0] if command else None}


class FieldConverter(dm.Base):
    """Conversions applied to a setting value while reading and writing it."""

    read: Converter | None = Field(default=None, description="Read conversion, False marks the setting as read-only")
    write: Converter | None = Field(default=None, description="Write conversion")

    @model_validator(mode="before")
    @classmethod
    def parse_converter(cls, converter):
        """

        Read a read/write converter pair, or one converter used for reading only.

        """

        if isinstance(converter, FieldConverter):
            return converter
        if converter is None:
            return {}
        if isinstance(converter, dict):
            return converter
        if isinstance(converter, tuple):
            if len(converter) != 2:
                raise ValueError(f"<converter> {converter} has {len(converter)} items")
            read, write = converter
            return {"read": read, "write": write}
        return {"read": converter}


class FieldDef(dm.Base):
    """Definition of one setting within a settings template."""

    hardware: int = Field(description="Bit mask of the ESP platforms the setting exists on")
    format: str | dict[str, FieldDef] = Field(description="struct format of the value, or the members of a group setting")
    address: FieldAddress = Field(default_factory=FieldAddress)
    data: FieldData = Field(default_factory=FieldData)
    converter: FieldConverter = Field(default_factory=FieldConverter)

    @model_validator(mode="before")
    @classmethod
    def parse_definition(cls, definition):
        """

        Read a settings field definition tuple into the model fields.

        """

        if isinstance(definition, FieldDef):
            return definition
        if isinstance(definition, dict):
            return definition
        if not isinstance(definition, (tuple, list)):
            raise ValueError(f"<fielddef> {definition} is not a sequence")
        if len(definition) not in (4, 5):
            raise ValueError(f"<fielddef> {definition} has {len(definition)} items")
        hardware, format_, address, data, *converter = definition
        return {
            "hardware": hardware,
            "format": format_,
            "address": address,
            "data": data,
            "converter": converter[0] if converter else None,
        }

    @property
    def strindex(self) -> int | None:
        """

        Position of the setting in the text pool of the loaded template, None when it is not an indexed string.

        """

        if self.address.strname is None:
            return None
        return state.CONFIG['info'].text_index(self.hardware, self.address.strname)


class ConfigInfo(dm.Base):
    """What was recognised in a decoded configuration image."""

    hardware: int = Field(description="Index of the ESP platform in Hardware.config_versions")
    version: int = Field(description="Tasmota version of the configuration data")
    template_version: int = Field(description="Tasmota version of the matching settings template")
    template_size: int = Field(description="Size of the settings data in the configuration image")
    template: dict[str, FieldDef] = Field(description="Field definitions of the matching settings template")
    textpools: dict[str, list[str]] = Field(description="Text pools of the platforms of the matching template")

    def text_index(self, hardware: int, name: str) -> int:
        """

        Position of a name in the text pool of a platform, -1 when the pool does not hold it.

        """

        pool = self.textpools.get(HARDWARE.hstr(hardware), [])
        return pool.index(name) if name in pool else -1


class Config(TypedDict):
    """

    The configuration data of one run, built up step by step by `decode()`.

    `encode` is the image as it was read and still scrambled, `decode` the settings block with the
    scrambling removed, and `header` the tar header of the appended setting files when there was one.
    `info` records the device and the matched settings template, `valuemapping` holds every field
    with its raw value and `groupmapping` the same data grouped by command. Both mappings carry a
    `header` entry of their own with the size, checksums and timestamp of the block, and a
    `settings` entry with the appended setting files.

    """

    encode: bytes
    decode: bytearray
    header: bytes | None
    info: ConfigInfo
    valuemapping: dict[str, object]
    groupmapping: dict[str, object]


class Template(dm.Base):
    """A settings definition valid from one Tasmota version on."""

    version: int = Field(description="First Tasmota version using this settings definition")
    size: int = Field(description="Size of the settings data")
    definition: dict[str, tuple | dict[str, list[str]]] = Field(description="Field definitions and text pools as written in the settings modules")

    model_config = ConfigDict(ignored_types=(cached_property,))

    @cached_property
    def fields(self) -> dict[str, FieldDef]:
        """

        Field definitions of this template, parsed on first use.

        """

        return {name: FieldDef.model_validate(fielddef) for name, fielddef in self.definition.items() if name != SETTINGVAR}

    @cached_property
    def textpools(self) -> dict[str, list[str]]:
        """

        Text pools of the platforms used by this template.

        """

        return self.definition.get(SETTINGVAR, {})
