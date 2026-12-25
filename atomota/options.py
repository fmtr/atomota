"""Options controlling how configuration data is read, decoded and written."""

from __future__ import annotations

import os.path
import urllib.parse
from enum import StrEnum

from corio import dm
from pydantic import Field


class SourceKind(StrEnum):
    """Transport a Tasmota configuration is read from or written to."""

    FILE = "file"
    HTTP = "http"
    MQTT = "mqtt"


class Options(dm.Base):
    """Settings used by the load, decode, backup and restore functions."""

    source: str | None = Field(default=None, description="File, Tasmota device or MQTT broker to work on")
    port: int | None = Field(default=None, description="HTTP or MQTT port, taken from the source when not given")
    username: str = Field(default="admin", description="Tasmota web or MQTT broker user")
    password: str | None = Field(default=None, description="Tasmota web or MQTT broker password")
    fulltopic: str = Field(default="", description="Tasmota MQTT fulltopic")
    keepalive: int = Field(default=60, description="MQTT keepalive timeout in seconds")
    cafile: str | None = Field(default=None, description="Certificate authority file enabling the MQTT TLS connection")
    certfile: str | None = Field(default=None, description="PEM encoded MQTT client certificate")
    keyfile: str | None = Field(default=None, description="PEM encoded MQTT client private key")
    insecure: bool = Field(default=False, description="Do not verify the hostname of the MQTT server certificate")
    extension: bool = Field(default=True, description="Append the file type extension to backup and restore filenames")
    dryrun: bool = Field(default=False, description="Simulate all writes to the source")
    forcerestore: bool = Field(default=False, description="Restore even if the configuration data is unchanged")
    jsonsort: bool = Field(default=True, description="Sort the JSON output by key")
    jsonindent: int | None = Field(default=None, description="Indent level of the pretty printed JSON output")
    jsoncompact: bool = Field(default=False, description="Write the JSON output without whitespace")
    jsonhidepw: bool = Field(default=False, description="Replace the passwords of the decoded data")
    jsonheader: bool = Field(default=True, description="Keep the 'header' key in the JSON output")
    filter: list[str] | None = Field(default=None, description="Limit the decoded data to these command groups")
    debug: bool = Field(default=False, description="Trace the MQTT protocol and validate the settings templates")
    verbose: bool = Field(default=False, description="Report every step of the run")
    forceversion: bool = Field(default=False, description="Decode configuration data of a Tasmota version newer than the newest supported one")

    @property
    def source_path(self) -> str:
        """The filesystem path of the source, removing a possible `file:` scheme."""

        urlparse = urllib.parse.urlparse(urllib.parse.quote(self.source, safe="/:@"))
        if urlparse.scheme != "file":
            return self.source

        return urllib.parse.unquote(urlparse.path)

    @property
    def source_kind(self) -> SourceKind:
        """The transport implied by the address in `source`."""

        scheme = urllib.parse.urlparse(urllib.parse.quote(self.source, safe="/:@")).scheme
        if scheme in ("http", "https"):
            return SourceKind.HTTP
        if scheme in ("mqtt", "mqtts"):
            return SourceKind.MQTT
        if scheme == "file" or os.path.isfile(self.source):
            return SourceKind.FILE
        return SourceKind.HTTP
