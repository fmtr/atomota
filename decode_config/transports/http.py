"""HTTP transport for Tasmota devices."""

from __future__ import annotations

import json
import re
import urllib.parse

import requests

from decode_config import state
from decode_config.constants import HTTP_TIMEOUT, STR_CODING, VERSION
from decode_config.errors import ConfigError, ExitCode
from decode_config.logs import LogType, log
from decode_config.net import get_content_type, get_http_parts, make_url, mask_password

UPLOAD_BUTTONS = (
    "Carga", "Caricamento", "Enviar", "Feltöltés", "Ladda upp", "Nahrání...", "Nahrávanie...",
    "Upload", "Verzenden", "Wgraj", "Yükleme", "Încărcăre", "Ανέβασμα", "Завантажити",
    "Загрузить", "Зареждане", "העלאה", "上传", "上傳", "업로드",
)
UPLOAD_OK = (
    "Başarıyla Tamamlandı", "Completato", "Exitosa", "Gelukt", "Lyckat", "Powodzenie", "Réussi",
    "Sikeres", "Successful", "Successo", "Succes", "erfolgreich", "úspešné.", "úspěšné.",
    "Επιτυχές", "Успешно", "Успішно", "הצליח", "已成功", "成功", "성공",
)


def get_tasmotaconfig(
    cmnd: str,
    host: str,
    port: int,
    username: str | None = "admin",
    password: str | None = None,
    contenttype: str | None = None,
) -> bytes:
    """

    Send a command to the Tasmota web server and return the response body.

    """

    url = make_url(host, port, cmnd)
    referer = make_url(host, port)
    auth = None
    if username is not None and password is not None:
        auth = (username, password)
    try:
        res = requests.get(url, auth=auth, headers={"referer": referer}, timeout=HTTP_TIMEOUT)
    except requests.exceptions.RequestException:
        # no exception details here, they contain the request url which may include the password
        raise ConfigError(ExitCode.HTTP_CONNECTION_ERROR, f"Failed to establish HTTP connection to '{host}:{port}'") from None

    if not res.ok:
        raise ConfigError(
            ExitCode.DOWNLOAD_CONFIG_ERROR,
            f"Error on http GET request for {mask_password(url)} - {res.status_code} {res.reason}",
        )

    if contenttype is not None and get_content_type(res) != contenttype:
        raise ConfigError(
            ExitCode.DOWNLOAD_CONFIG_ERROR,
            "Device did not respond properly, maybe Tasmota webserver admin mode is disabled (WebServer 2)",
        )

    return res.content


def get_tasmotahostname(host: str, port: int, username: str | None = "admin", password: str | None = None) -> str | None:
    """

    Ask a Tasmota device for its real hostname.

    """

    loginstr = ""
    if password is not None:
        loginstr = f"user={urllib.parse.quote(username)}&password={urllib.parse.quote(password)}&"
    body = get_tasmotaconfig(f"cm?{loginstr}cmnd=status%205", host, port, username=username, password=password)
    try:
        jsonbody = json.loads(str(body, STR_CODING))
    except ValueError as err:
        # json.JSONDecodeError and UnicodeDecodeError are both ValueError
        raise ConfigError(
            ExitCode.DOWNLOAD_CONFIG_ERROR,
            f"Device '{host}:{port}' did not respond with valid JSON on hostname request ({err})"
            " - wrong login data or Tasmota webserver admin mode disabled?",
        ) from err

    statusnet = jsonbody.get("StatusNET")
    if statusnet is None:
        return None
    hostname = statusnet.get("Hostname")
    if hostname is not None and state.OPTIONS.verbose:
        log(msg=f"Hostname for '{host}' retrieved: '{hostname}'", type_=LogType.INFO)

    return hostname


def pull_http() -> bytes:
    """

    Download the encrypted configuration data from a Tasmota device by http.

    """

    _, http_host, http_port, http_username, http_password = get_http_parts()
    log(msg=f"Load data by http from device '{http_host}'", type_=LogType.INFO)

    return get_tasmotaconfig("dl", http_host, http_port, http_username, http_password, contenttype="application/octet-stream")


def push_http(encode_cfg: bytes | bytearray) -> None:
    """

    Upload encrypted configuration data to a Tasmota device by http.

    """

    _, http_host, http_port, http_username, http_password = get_http_parts()

    # get restore config page first to set internal Tasmota vars
    get_tasmotaconfig("rs?", http_host, http_port, http_username, http_password, contenttype="text/html")

    url = make_url(http_host, http_port, "u2")
    auth = None
    if http_username is not None and http_password is not None:
        auth = (http_username, http_password)
    files = {"u2": (f"decode-config_v{VERSION}.dmp", encode_cfg)}
    referer = make_url(http_host, http_port)
    try:
        res = requests.post(url, auth=auth, files=files, headers={"referer": referer}, timeout=HTTP_TIMEOUT)
    except requests.exceptions.RequestException as err:
        raise ConfigError(ExitCode.UPLOAD_CONFIG_ERROR, f"Error on http POST request for {mask_password(url)} - {err}") from err

    if not res.ok:
        raise ConfigError(
            ExitCode.UPLOAD_CONFIG_ERROR,
            f"Error on http POST request for {mask_password(url)} - {res.status_code} {res.reason}",
        )

    if get_content_type(res) != "text/html":
        raise ConfigError(
            ExitCode.UPLOAD_CONFIG_ERROR,
            "Device did not response properly, may be Tasmota webserver admin mode is disabled (WebServer 2)",
        )

    body = res.text
    upload_page = find_word(body, UPLOAD_BUTTONS)
    if upload_page < 0:
        raise ConfigError(ExitCode.UPLOAD_CONFIG_ERROR, "Device did not response properly with upload result page")

    body = body[upload_page:]
    if find_word(body, UPLOAD_OK) < 0:
        raise ConfigError(ExitCode.UPLOAD_CONFIG_ERROR, f"Device reported an upload error: {upload_error_reason(body)}")


def find_word(body: str, words: tuple[str, ...]) -> int:
    """

    Position of the first word occurring in `body`, or -1 when none of them occurs.

    """

    for word in words:
        position = body.find(word)
        if position >= 0:
            return position

    return -1


def upload_error_reason(body: str) -> str:
    """

    Extract the reason a Tasmota device gave for a failed upload.

    """

    errmatch = re.search(r"<font\s*color='[#0-9a-fA-F]+'>(\S*)</font></b><br><br>(.*)<br>", body)
    if errmatch is None:
        return "Unknown error"

    return errmatch.group(2)
