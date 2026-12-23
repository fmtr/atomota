"""HTTP transport for Tasmota devices."""

import json
import os.path
import re
import requests
import sys
import urllib
from decode_config.constants import DEFAULTS, HTTP_TIMEOUT, METADATA, STR_CODING
from decode_config.errors import ExitCode
from decode_config.logs import LogType, lineno, log
from decode_config.net import get_content_type, get_http_parts, make_url, mask_password
from decode_config import state
def get_tasmotaconfig(cmnd, host, port, username=DEFAULTS['source']['username'], password=None, contenttype=None):
    """
    Tasmota http request

    @param host:
        hostname or IP of Tasmota device
    @param port:
        http port of Tasmota device
    @param username:
        optional username for Tasmota web login
    @param password
        optional password for Tasmota web login

    @return:
        binary config data (encrypted) or None on error
    """
    # read config direct from device via http
    url = make_url(host, port, cmnd)
    referer = make_url(host, port)
    auth = None
    if username is not None and password is not None:
        auth = (username, password)
    try:
        res = requests.get(url, auth=auth, headers={'referer': referer}, timeout=HTTP_TIMEOUT)
    except requests.exceptions.RequestException:
        # no exception details here, they contain the request url which may include the password
        log(ExitCode.HTTP_CONNECTION_ERROR, f"Failed to establish HTTP connection to '{host}:{port}'")

    if not res.ok:
        log(res.status_code, f"Error on http GET request for {mask_password(url)} - {res.reason}", line=lineno())

    if contenttype is not None and get_content_type(res) != contenttype:
        log(ExitCode.DOWNLOAD_CONFIG_ERROR, "Device did not respond properly, maybe Tasmota webserver admin mode is disabled (WebServer 2)", line=lineno())

    return res.status_code, res.content

def get_tasmotahostname(host, port, username=DEFAULTS['source']['username'], password=None):
    """
    Get Tasmota hostname from device

    @param host:
        hostname or IP of Tasmota device
    @param port:
        http port of Tasmota device
    @param username:
        optional username for Tasmota web login
    @param password
        optional password for Tasmota web login

    @return:
        Tasmota real hostname or None on error
    """
    hostname = None

    loginstr = ""
    if password is not None:
        loginstr = f"user={urllib.parse.quote(username)}&password={urllib.parse.quote(password)}&"
    # get hostname
    _, body = get_tasmotaconfig(f"cm?{loginstr}cmnd=status%205", host, port, username=username, password=password)
    if body is not None:
        try:
            jsonbody = json.loads(str(body, STR_CODING))
        except ValueError as err:   # json.JSONDecodeError and UnicodeDecodeError are both ValueError
            log(ExitCode.DOWNLOAD_CONFIG_ERROR, f"Device '{host}:{port}' did not respond with valid JSON on hostname request ({err}) - wrong login data or Tasmota webserver admin mode disabled?", line=lineno())
        statusnet = jsonbody.get('StatusNET', None)
        if statusnet is not None:
            hostname = statusnet.get('Hostname', None)
            if hostname is not None:
                if state.ARGS.verbose:
                    log(msg=f"Hostname for '{host}' retrieved: '{hostname}'", type_=LogType.INFO)

    return hostname

def pull_http():
    """
    Download binary data to a Tasmota host using http

    @return:
        binary config data (encrypted) or None on error
    """
    _, http_host, http_port, http_username, http_password = get_http_parts()

    if state.ARGS.verbose or ((state.ARGS.backupfile is not None or state.ARGS.restorefile is not None) and not state.ARGS.output):
        log(msg=f"Load data by http from device '{http_host}'", type_=LogType.INFO if state.ARGS.verbose else None)

    _, body = get_tasmotaconfig('dl', http_host, http_port, http_username, http_password, contenttype='application/octet-stream')

    return body

def push_http(encode_cfg):
    """
    Upload binary data to a Tasmota host using http

    @param encode_cfg:
        encrypted binary data (bytes/bytearray) of the Tasmota config

    @return
        errorcode, errorstring
        errorcode=0 if success, otherwise http response or exception code
    """
    _, http_host, http_port, http_username, http_password = get_http_parts()

    # get restore config page first to set internal Tasmota vars
    responsecode, body = get_tasmotaconfig('rs?', http_host, http_port, http_username, http_password, contenttype='text/html')
    if body is None:
        return responsecode, "ERROR"

    # ~ # post data
    url = make_url(http_host, http_port, "u2")
    auth = None
    if http_username is not None and http_password is not None:
        auth = (http_username, http_password)
    files = {'u2':(f"{os.path.basename(sys.argv[0])}_v{METADATA['VERSION_BUILD']}.dmp", encode_cfg)}
    referer = make_url(http_host, http_port)
    try:
        res = requests.post(url, auth=auth, files=files, headers={'referer': referer}, timeout=HTTP_TIMEOUT)
    except requests.exceptions.RequestException as err:
        log(ExitCode.UPLOAD_CONFIG_ERROR, f"Error on http POST request for {mask_password(url)} - {err}", line=lineno())

    if not res.ok:
        log(res.status_code, f"Error on http POST request for {mask_password(url)} - {res.reason}", line=lineno())

    if get_content_type(res) != 'text/html':
        log(ExitCode.UPLOAD_CONFIG_ERROR, "Device did not response properly, may be Tasmota webserver admin mode is disabled (WebServer 2)", line=lineno())

    body = res.text

    find_upload = -1
    for key in ("Carga", "Caricamento", "Enviar", "Feltöltés", "Ladda upp", "Nahrání...", "Nahrávanie...", "Upload", "Verzenden", "Wgraj", "Yükleme", "Încărcăre", "Ανέβασμα", "Завантажити", "Загрузить", "Зареждане", "העלאה", "上传", "上傳", "업로드"):
        find_upload = body.find(key)
        if find_upload >= 0:
            break
    if find_upload < 0:
        return ExitCode.UPLOAD_CONFIG_ERROR, "Device did not response properly with upload result page"

    body = body[find_upload:]
    if sum(map(lambda s: body.find(s) >= 0, ("Başarıyla Tamamlandı", "Completato", "Exitosa", "Gelukt", "Lyckat", "Powodzenie", "Réussi", "Sikeres", "Successful", "Successo", "Succes", "erfolgreich", "úspešné.", "úspěšné.", "Επιτυχές", "Успешно", "Успішно", "הצליח", "已成功", "成功", "성공"))) < 1:
        errmatch = re.search(r"<font\s*color='[#0-9a-fA-F]+'>(\S*)</font></b><br><br>(.*)<br>", body)
        reason = "Unknown error"
        if errmatch and len(errmatch.groups()) > 1:
            reason = errmatch.group(2)
        return ExitCode.UPLOAD_CONFIG_ERROR, reason

    return 0, 'OK'
