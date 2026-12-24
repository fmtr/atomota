"""URL and topic construction for the HTTP and MQTT sources."""

import re
import urllib
from decode_config.constants import DEFAULT_PORT_HTTP, DEFAULT_PORT_HTTPS, DEFAULT_PORT_MQTT, DEFAULT_PORT_MQTTS, SSL_MODULE
from decode_config.errors import ExitCode
from decode_config.logs import LogType, lineno, log
from decode_config import state
def make_url(host, port=80, location=''):
    """
    Create a Tasmota host url

    @param host:
        hostname or IP of Tasmota host
    @param port:
        port number to use for http connection
    @param location:
        http url location

    @return:
        Tasmota http url
    """
    return f"http://{host}{':' if port != 80 else ''}{port if port != 80 else ''}/{location}"

def mask_password(url):
    """
    Mask a password given in the query part of an url (user=..&password=..) to not expose it in log output

    @param url:
        url to mask

    @return:
        url with masked password
    """
    return re.sub(r'(password=)[^&]*', r'\1***', url, flags=re.IGNORECASE)

def get_content_type(res):
    """
    Get the media type of a http response without parameters like charset

    @param res:
        requests response

    @return:
        lower case media type, e.g. 'text/html', or '' if the response has no Content-Type header
    """
    return res.headers.get('Content-Type', '').split(';')[0].strip().lower()

def get_http_parts():
    """
    Get http connection parameter parts from url/hostnme/ip and optional arguments

    @return
        http_host, http_port, http_username, http_password
    """
    http_scheme = 'http'
    http_host = state.OPTIONS.source
    http_port = state.OPTIONS.port
    http_username = state.OPTIONS.username
    http_password = state.OPTIONS.password
    try:
        URLPARSE = urllib.parse.urlparse(urllib.parse.quote(state.OPTIONS.source, safe='/:@'))
        if URLPARSE.netloc:
            if URLPARSE.scheme is not None:
                http_scheme = URLPARSE.scheme
            if URLPARSE.hostname is not None:
                http_host = urllib.parse.unquote(URLPARSE.hostname)
            if URLPARSE.port is not None:
                http_port = URLPARSE.port
            if URLPARSE.username is not None:
                http_username = urllib.parse.unquote(URLPARSE.username)
            if URLPARSE.password is not None:
                http_password = urllib.parse.unquote(URLPARSE.password)
    except (ValueError, TypeError):
        pass
    if not SSL_MODULE:
        log(ExitCode.MODULE_NOT_FOUND,
            f"Missing python SSL module - HTTP scheme '{http_scheme}' not possible, use http instead",
            type_=LogType.WARNING,
            line=lineno())
        state.OPTIONS.source = state.OPTIONS.source.replace('https', 'http')
        http_scheme = 'http'
    if http_port is None:
        try:
            http_port = DEFAULT_PORT_HTTPS if http_scheme[-1] == 's' else DEFAULT_PORT_HTTP
        except (IndexError, TypeError):
            http_port = DEFAULT_PORT_HTTP

    return http_scheme, http_host, http_port, http_username, http_password

def get_mqtt_parts():
    """
    Get mqtt connection parameter parts from url/hostnme/ip and optional arguments

    @return
        mqtt_host, mqtt_port, mqtt_topic, mqtt_username, mqtt_password, http_password
    """
    mqtt_scheme = 'mqtt'
    mqtt_host = state.OPTIONS.source
    mqtt_port = state.OPTIONS.port
    mqtt_topic =  state.OPTIONS.fulltopic
    mqtt_username = state.OPTIONS.username
    mqtt_password = state.OPTIONS.password
    http_password = state.OPTIONS.password
    try:
        URLPARSE = urllib.parse.urlparse(urllib.parse.quote(state.OPTIONS.source, safe='/:@'))
        if URLPARSE.netloc:
            if URLPARSE.scheme is not None:
                mqtt_scheme = URLPARSE.scheme
            if URLPARSE.hostname is not None:
                mqtt_host = urllib.parse.unquote(URLPARSE.hostname)
            if URLPARSE.port is not None:
                mqtt_port = URLPARSE.port
            if URLPARSE.path is not None and URLPARSE.path != '':
                mqtt_topic = urllib.parse.unquote(URLPARSE.path)[1:]
            if URLPARSE.username is not None:
                mqtt_username = urllib.parse.unquote(URLPARSE.username)
            if URLPARSE.password is not None:
                mqtt_password = urllib.parse.unquote(URLPARSE.password)
                if state.OPTIONS.password is None:
                    http_password = mqtt_password
    except (ValueError, TypeError):
        pass
    if not SSL_MODULE and len(mqtt_scheme) and mqtt_scheme[-1] == 's':
        log(ExitCode.MODULE_NOT_FOUND,
            f"Missing python SSL module - MQTT scheme '{mqtt_scheme}' not possible, use mqtt instead",
            type_=LogType.WARNING,
            line=lineno())
        state.OPTIONS.source = state.OPTIONS.source.replace('mqtts', 'mqtt')
        mqtt_scheme = 'mqtt'
    if mqtt_port is None:
        try:
            mqtt_port = DEFAULT_PORT_MQTTS if mqtt_scheme[-1] == 's' else DEFAULT_PORT_MQTT
        except (IndexError, TypeError):
            mqtt_port = DEFAULT_PORT_MQTT
    return mqtt_scheme, mqtt_host, mqtt_port, mqtt_topic, mqtt_username, mqtt_password, http_password
