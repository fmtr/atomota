"""MQTT transport for Tasmota devices."""

from __future__ import annotations

import base64
from datetime import datetime
import hashlib
import json
from paho.mqtt import client as mqtt
import re
import ssl
import time

from decode_config import state
from decode_config.constants import (
    HIDDEN_PASSWORD,
    MQTT_FILETYPE,
    MQTT_MESSAGE_MAX_SIZE,
    MQTT_TIMEOUT,
    STR_CODING,
)
from decode_config.errors import ConfigError, ExitCode
from decode_config.logs import LogType, log
from decode_config.net import get_mqtt_parts

CONNECT_TIMEOUT = 200     # 0.01s steps to wait for the CONNACK
ACK_TIMEOUT = MQTT_TIMEOUT // 10     # 0.01s steps to wait for a Tasmota acknowledge
FILE_ERRORS = {"1": "Wrong password", "2": "Bad chunk size", "3": "Invalid file type"}


def mqtt_maketopic(mqtt_topic: str, prefix: str, cmnd: str) -> str:
    """

    Make the Tasmota command or stat topic of a topic template.

    """

    cmnd = cmnd.upper() if prefix == "stat" else cmnd.lower()
    return re.sub(r"\bstat\b|\btele\b|\bcmnd\b|\%prefix\%", prefix, mqtt_topic).rstrip("/") + "/" + cmnd


def trace(text: str) -> None:
    """

    Write a line of the MQTT protocol trace when the debug option is set.

    """

    if state.OPTIONS.debug:
        log(msg=f"{datetime.now():%Y-%m-%d %H:%M:%S.%f}: {text}", type_=LogType.INFO)


def transfer_error(root: dict, key: str) -> str | None:
    """

    The error a Tasmota file transfer reported, or None while it is still running.

    """

    if key in root:
        rcv_code = root[key]
        if "Aborted" in rcv_code:
            return "Aborted"
        if "MD5 mismatch" in rcv_code:
            return "MD5 mismatch"
        if "Error" in rcv_code:
            for digit, reason in FILE_ERRORS.items():
                if digit in rcv_code:
                    return reason
            return f"Receive code {rcv_code}"
    if root.get("Command") == "Error":
        return "Command error"

    return None


def connect_client(
    scheme: str,
    host: str,
    port: int,
    username: str | None,
    password: str | None,
    on_message,
) -> mqtt.Client:
    """

    Connect a paho MQTT client to the broker and wait for the CONNACK.

    """

    connack = []

    def on_connect(client, userdata, flags, reason_code, properties=None):
        connack.append(reason_code.value)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = on_message
    if scheme[-1] == "s" or state.OPTIONS.cafile is not None:
        client.tls_set(state.OPTIONS.cafile,
                       certfile=state.OPTIONS.certfile,
                       keyfile=state.OPTIONS.keyfile,
                       cert_reqs=ssl.CERT_REQUIRED)
        client.tls_insecure_set(state.OPTIONS.insecure)
    if username is not None and password is not None:
        client.username_pw_set(username, password)
    try:
        client.connect(host, port, state.OPTIONS.keepalive)
    except (OSError, ValueError) as err:
        raise ConfigError(ExitCode.MQTT_CONNECTION_ERROR, f"Failed to establish MQTT connection to '{host}:{port}': {err}") from err

    client.loop_start()
    for _ in range(CONNECT_TIMEOUT):
        if connack:
            break
        time.sleep(0.01)
    else:
        raise ConfigError(ExitCode.MQTT_CONNECTION_ERROR, f"Failed to establish MQTT connection to '{host}:{port}': Connection timeout")

    if connack[0] != mqtt.MQTT_ERR_SUCCESS:
        raise ConfigError(
            ExitCode.MQTT_CONNECTION_ERROR,
            f"Failed to establish MQTT connection to '{host}:{port}': Code {connack[0]} - {mqtt.connack_string(connack[0])}",
        )

    return client


def pull_mqtt(use_base64: bool = True) -> bytes:
    """

    Download the encrypted configuration data from a Tasmota device by MQTT.

    """

    mqtt_scheme, mqtt_host, mqtt_port, mqtt_topic, mqtt_username, mqtt_password, tasmota_mqtt_password = get_mqtt_parts()
    log(msg=f"Load data by mqtt using '{state.OPTIONS.source}'", type_=LogType.INFO)

    cmnd = "FILEDOWNLOAD"
    topic_publish = mqtt_maketopic(mqtt_topic, "cmnd", cmnd)

    dobj = None
    ack_flag = False
    err_flag = False
    err_str = ""
    file_name = ""
    file_id = 0
    file_type = 0
    file_size = 0
    file_md5 = ""
    in_hash_md5 = hashlib.md5()

    def on_message(client, userdata, msg):
        nonlocal ack_flag, err_flag, err_str, file_name, file_id, file_type, file_size, file_md5, dobj

        base64_data = ""
        rcv_id = 0
        trace(f"on_message - payload {msg.payload.decode(STR_CODING)}")
        try:
            root = json.loads(msg.payload.decode(STR_CODING))
            error = transfer_error(root, "FileDownload")
            if error is not None:
                err_str = error
                err_flag = True
                return
            file_name = root.get("File", file_name)
            rcv_id = root.get("Id", rcv_id)
            file_type = root.get("Type", file_type)
            file_size = root.get("Size", file_size)
            base64_data = root.get("Data", base64_data)
            file_md5 = root.get("Md5", file_md5)
        except (ValueError, TypeError, KeyError, AttributeError):
            pass

        trace(f"on_message - use_base64={use_base64}, file_id={file_id}, rcv_id={rcv_id},"
              f" file_type={file_type}, file_size={file_size}, file_md5={file_md5}, in_hash_md5={in_hash_md5.hexdigest()}")

        if dobj is None and file_id == 0 and rcv_id > 0 and file_size > 0 and file_type > 0 and file_name:
            file_id = rcv_id
            dobj = bytearray()
        elif use_base64 and file_id > 0 and file_id != rcv_id:
            err_str = f"FileID mismatch ({file_id}!={rcv_id})"
            err_flag = True
            return

        if file_md5 == "" and file_name:
            chunk = b""
            if use_base64 and base64_data:
                chunk = base64.decodebytes(base64_data.encode(STR_CODING))
            if not use_base64 and rcv_id == 0:
                chunk = msg.payload
            if chunk:
                in_hash_md5.update(chunk)
                dobj += chunk

        if file_md5 != "" and in_hash_md5.hexdigest() != file_md5:
            err_str = "MD5 mismatch"
            err_flag = True

        ack_flag = False

    def wait_for_ack():
        nonlocal ack_flag, err_flag, err_str

        for _ in range(ACK_TIMEOUT):
            if not ack_flag or err_flag:
                break
            time.sleep(0.01)
        else:
            err_str = "Timeout"
            err_flag = True

        return ack_flag

    client = connect_client(mqtt_scheme, mqtt_host, mqtt_port, mqtt_username, mqtt_password, on_message)
    try:
        client.subscribe(mqtt_maketopic(mqtt_topic, "stat", cmnd))

        data = {"Password": tasmota_mqtt_password, "Type": MQTT_FILETYPE}
        if not use_base64:
            data["Binary"] = 1
        client.publish(topic_publish, json.dumps(data))
        trace(f"client.publish({topic_publish}, {json.dumps({**data, 'Password': HIDDEN_PASSWORD})})")

        ack_flag = True
        while True:
            if wait_for_ack():                  # We use Ack here
                client.publish(topic_publish, "0")   # Abort any failed download
                trace(f'client.publish({topic_publish}, "0")')
                break
            if file_md5:                        # the transfer finished
                break
            client.publish(topic_publish, "?")  # Request chunk
            trace(f'client.publish({topic_publish}, "?")')
            ack_flag = True
    finally:
        client.disconnect()
        client.loop_stop()

    if err_flag:
        raise ConfigError(ExitCode.DOWNLOAD_CONFIG_ERROR, f"Error during MQTT data processing: {err_str}")

    file_type_name = "Settings" if file_type == MQTT_FILETYPE else "Data"
    if state.OPTIONS.verbose:
        log(msg=f"{file_type_name} downloaded by MQTT as {file_name}", type_=LogType.INFO)

    if dobj is None:
        raise ConfigError(ExitCode.DOWNLOAD_CONFIG_ERROR, "No configuration data was received by MQTT")

    return bytes(dobj)


def push_mqtt(encode_cfg: bytes | bytearray, use_base64: bool = True) -> None:
    """

    Upload encrypted configuration data to a Tasmota device by MQTT.

    """

    mqtt_scheme, mqtt_host, mqtt_port, mqtt_topic, mqtt_username, mqtt_password, tasmota_mqtt_password = get_mqtt_parts()

    cmnd = "FILEUPLOAD"
    topic_publish = mqtt_maketopic(mqtt_topic, "cmnd", cmnd)

    dobj = encode_cfg
    ack_flag = False
    err_flag = False
    err_str = ""
    file_id = int(time.time() * 10000000 % 253) + 2   # id must be between 2 and 254
    file_chunk_size = MQTT_MESSAGE_MAX_SIZE           # Tasmota MQTT max message size

    def on_message(client, userdata, msg):
        nonlocal ack_flag, err_flag, err_str, file_chunk_size

        trace(f"on_message - payload {msg.payload.decode(STR_CODING)}")
        try:
            root = json.loads(msg.payload.decode(STR_CODING))
            error = transfer_error(root, "FileUpload")
            if error is not None:
                err_str = error
                err_flag = True
                return
            if root.get("Id") == file_id:
                file_chunk_size = root.get("MaxSize", file_chunk_size)
        except (ValueError, TypeError, KeyError, AttributeError):
            pass

        ack_flag = False

    def wait_for_ack():
        nonlocal ack_flag, err_flag, err_str

        for _ in range(ACK_TIMEOUT):
            if not ack_flag or err_flag:
                break
            time.sleep(0.01)
        else:
            err_str = "Timeout"
            err_flag = True

        return ack_flag

    client = connect_client(mqtt_scheme, mqtt_host, mqtt_port, mqtt_username, mqtt_password, on_message)
    try:
        client.subscribe(mqtt_maketopic(mqtt_topic, "stat", cmnd))
        client.publish(topic_publish, json.dumps({"Password": tasmota_mqtt_password,
                                                  "File": "decode-config.dmp",
                                                  "Id": file_id,
                                                  "Type": MQTT_FILETYPE,
                                                  "Size": len(encode_cfg)}))
        out_hash_md5 = hashlib.md5()

        ack_flag = True
        while True:
            if wait_for_ack():                  # We use Ack here
                client.publish(topic_publish, "0")   # Abort any failed upload
                break
            chunk, dobj = dobj[:file_chunk_size], dobj[file_chunk_size:]
            if not chunk:
                client.publish(topic_publish, json.dumps({"Id": file_id, "Md5": out_hash_md5.hexdigest()}, separators=(",", ":")))
                break
            out_hash_md5.update(chunk)
            if use_base64:
                base64_data = base64.b64encode(chunk).decode(STR_CODING)
                client.publish(topic_publish, json.dumps({"Id": file_id, "Data": base64_data}, separators=(",", ":")))
            else:
                client.publish(f"{topic_publish}201", chunk)
            ack_flag = True
    finally:
        client.disconnect()
        client.loop_stop()

    if err_flag:
        raise ConfigError(ExitCode.UPLOAD_CONFIG_ERROR, f"Error during MQTT data processing: {err_str}")

    if state.OPTIONS.verbose:
        log(msg="Settings uploaded by MQTT", type_=LogType.INFO)
