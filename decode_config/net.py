"""URL and topic construction for the HTTP and MQTT sources."""

from __future__ import annotations

import re
import urllib.parse

import requests

from decode_config import state
from decode_config.constants import (
    DEFAULT_PORT_HTTP,
    DEFAULT_PORT_HTTPS,
    DEFAULT_PORT_MQTT,
    DEFAULT_PORT_MQTTS,
)


def make_url(host: str, port: int = 80, location: str = "") -> str:
    """Build the url of a Tasmota web page."""

    separator = ":" if port != 80 else ""
    portstr = port if port != 80 else ""
    return f"http://{host}{separator}{portstr}/{location}"


def mask_password(url: str) -> str:
    """Hide the password of an url query to keep it out of the log output."""

    return re.sub(r"(password=)[^&]*", r"\1***", url, flags=re.IGNORECASE)


def get_content_type(res: requests.Response) -> str:
    """Get the media type of a http response without parameters like charset."""

    return res.headers.get("Content-Type", "").split(";")[0].strip().lower()


def get_http_parts() -> tuple[str, str, int, str | None, str | None]:
    """Split `Options.source` into the http scheme, host, port and login."""

    http_scheme = "http"
    http_host = state.OPTIONS.source
    http_port = state.OPTIONS.port
    http_username = state.OPTIONS.username
    http_password = state.OPTIONS.password
    urlparse = urllib.parse.urlparse(urllib.parse.quote(state.OPTIONS.source, safe="/:@"))
    if urlparse.netloc:
        if urlparse.scheme:
            http_scheme = urlparse.scheme
        if urlparse.hostname is not None:
            http_host = urllib.parse.unquote(urlparse.hostname)
        if urlparse.port is not None:
            http_port = urlparse.port
        if urlparse.username is not None:
            http_username = urllib.parse.unquote(urlparse.username)
        if urlparse.password is not None:
            http_password = urllib.parse.unquote(urlparse.password)
    if http_port is None:
        http_port = DEFAULT_PORT_HTTPS if http_scheme[-1] == "s" else DEFAULT_PORT_HTTP

    return http_scheme, http_host, http_port, http_username, http_password


def get_mqtt_parts() -> tuple[str, str, int, str, str | None, str | None, str | None]:
    """Split `Options.source` into the mqtt scheme, host, port, topic and login."""

    mqtt_scheme = "mqtt"
    mqtt_host = state.OPTIONS.source
    mqtt_port = state.OPTIONS.port
    mqtt_topic = state.OPTIONS.fulltopic
    mqtt_username = state.OPTIONS.username
    mqtt_password = state.OPTIONS.password
    http_password = state.OPTIONS.password
    urlparse = urllib.parse.urlparse(urllib.parse.quote(state.OPTIONS.source, safe="/:@"))
    if urlparse.netloc:
        if urlparse.scheme:
            mqtt_scheme = urlparse.scheme
        if urlparse.hostname is not None:
            mqtt_host = urllib.parse.unquote(urlparse.hostname)
        if urlparse.port is not None:
            mqtt_port = urlparse.port
        if urlparse.path:
            mqtt_topic = urllib.parse.unquote(urlparse.path)[1:]
        if urlparse.username is not None:
            mqtt_username = urllib.parse.unquote(urlparse.username)
        if urlparse.password is not None:
            mqtt_password = urllib.parse.unquote(urlparse.password)
            if state.OPTIONS.password is None:
                http_password = mqtt_password
    if mqtt_port is None:
        mqtt_port = DEFAULT_PORT_MQTTS if mqtt_scheme[-1] == "s" else DEFAULT_PORT_MQTT

    return mqtt_scheme, mqtt_host, mqtt_port, mqtt_topic, mqtt_username, mqtt_password, http_password
