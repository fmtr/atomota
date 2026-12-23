"""MQTT transport for Tasmota devices."""

import base64
from datetime import datetime, timezone
import hashlib
import json
from paho.mqtt import client as mqtt
import re
import ssl
import time
from decode_config.constants import HIDDEN_PASSWORD, MQTT_FILETYPE, MQTT_MESSAGE_MAX_SIZE, MQTT_TIMEOUT, SSL_MODULE, STR_CODING
from decode_config.errors import ExitCode
from decode_config.logs import LogType, lineno, log
from decode_config.net import get_mqtt_parts
from decode_config import state
def mqtt_maketopic(mqtt_topic, prefix, cmnd):
    """
    Make command or stat topic from given topic

    @param topic
        topic given by user via mqtt(s):// or --fulltopic param
    @param iscmnd
        True if generate Tasmota command topic, otherwise stat topic
    @param isdownload
        True generate Tasmota command for download topic otherwise for upload

    @return:
        topic to use for MQTT transport
    """
    if prefix == 'stat':
        cmnd = cmnd.upper()
    else:
        cmnd = cmnd.lower()
    return re.sub(r'\bstat\b|\btele\b|\bcmnd\b|\%prefix\%', prefix, mqtt_topic).rstrip('/')+"/"+cmnd

def pull_mqtt(use_base64=True):
    """
    Download binary data from a Tasmota host using mqtt

    @param use_base64
        optional True if using base64 data transfer, otherwise binary data transfer

    @return:
        binary config data (encrypted) or None on error
    """
    mqtt_scheme, mqtt_host, mqtt_port, mqtt_topic, mqtt_username, mqtt_password, tasmota_mqtt_password = get_mqtt_parts()

    if state.ARGS.verbose or ((state.ARGS.backupfile is not None or state.ARGS.restorefile is not None) and not state.ARGS.output):
        log(msg=f"Load data by mqtt using '{state.ARGS.mqttsource}'", type_=LogType.INFO if state.ARGS.verbose else None)

    cmnd = 'FILEDOWNLOAD'
    topic_publish = mqtt_maketopic(mqtt_topic, 'cmnd', cmnd)

    dobj = None

    ack_flag = False
    err_flag = False
    err_str = ""

    file_name = ""
    file_id = 0
    file_type = 0
    file_size = 0
    file_md5 = ""

    # The callback for when subscribe message is received
    def on_message(client, userdata, msg):
        nonlocal ack_flag
        nonlocal err_flag
        nonlocal err_str
        nonlocal file_name
        nonlocal file_id
        nonlocal file_type
        nonlocal file_size
        nonlocal file_md5
        nonlocal dobj

        base64_data = ""
        rcv_id = 0

        if state.ARGS.debug:
            print(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')}: on_message - payload {msg.payload.decode(STR_CODING)}")
        try:
            root = json.loads(msg.payload.decode(STR_CODING))
            if root:
                if "FileDownload" in root:
                    rcv_code = root["FileDownload"]
                    if "Aborted" in rcv_code:
                        err_str ="Aborted"
                        err_flag = True
                        return
                    if "Started" in rcv_code:
                        return
                    if "Error" in rcv_code:
                        if "1" in rcv_code:
                            err_str ="Wrong password"
                        else:
                            if "2" in rcv_code:
                                err_str ="Bad chunk size"
                            else:
                                if "3" in rcv_code:
                                    err_str ="Invalid file type"
                                else:
                                    err_str ="Receive code "+rcv_code
                        err_flag = True
                        return
                if "Command" in root:
                    rcv_code = root["Command"]
                    if rcv_code == "Error":
                        err_str ="Command error"
                        err_flag = True
                        return
                if "File" in root:
                    file_name = root["File"]
                if "Id" in root:
                    rcv_id = root["Id"]
                if "Type" in root:
                    file_type = root["Type"]
                if "Size" in root:
                    file_size = root["Size"]
                if "Data" in root:
                    base64_data = root["Data"]
                if "Md5" in root:
                    file_md5 = root["Md5"]
        except (ValueError, TypeError, KeyError):
            pass

        if state.ARGS.debug:
            print(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')}: on_message - use_base64={use_base64}, file_id={file_id}, rcv_id={rcv_id}, file_type={file_type}, file_size={file_size}, file_md5={file_md5}, in_hash_md5={in_hash_md5.hexdigest()}")

        if dobj is None and file_id == 0 and rcv_id > 0 and file_size > 0 and file_type > 0 and file_name:
            file_id = rcv_id
            dobj = bytearray()
        else:
            if use_base64 and file_id > 0 and file_id != rcv_id and "Id" in rcv_code:
                err_str = f"FileID mismatch ({file_id}!={rcv_id})"
                err_flag = True
                return

        if file_md5 == "" and file_name:
            if use_base64 and base64_data:
                base64_decoded_data = base64_data.encode(STR_CODING)
                chunk = base64.decodebytes(base64_decoded_data)
                in_hash_md5.update(chunk)    # Update hash
                dobj += chunk
            if not use_base64 and 0 == rcv_id:
                chunk = msg.payload
                in_hash_md5.update(chunk)    # Update hash
                dobj += chunk

        if file_md5 != "":
            md5_hash = in_hash_md5.hexdigest()
            if md5_hash != file_md5:
                err_str ="MD5 mismatch"
                err_flag = True

        ack_flag = False

    def wait_for_ack():
        nonlocal err_flag
        nonlocal err_str

        timeout = MQTT_TIMEOUT/10
        while ack_flag and not err_flag and timeout > 0:
            time.sleep(0.01)
            timeout = timeout -1

        if 0 == timeout:
            err_str ="Timeout"
            err_flag = True

        return ack_flag

    conn_rc = 0
    conn_flag = False
    def on_connect(client, userdata, flags, rc, properties=None):   # pylint: disable=unused-argument
        # paho-mqtt 1.x: (client, userdata, flags, rc)
        # paho-mqtt >= 2.0 (VERSION2): (client, userdata, flags, reason_code, properties)
        nonlocal conn_rc
        nonlocal conn_flag

        conn_rc = getattr(rc, 'value', rc)     # ReasonCode object (2.x) -> int
        conn_flag = True

    def wait_for_connect():

        timeout = 200
        while not conn_flag and timeout > 0:
            time.sleep(0.01)
            timeout = timeout -1

        return 0 != timeout


    # create a paho MQTT client, compatible with paho-mqtt 1.x and >= 2.0
    try:
        # paho-mqtt >= 2.0 requires the callback API version, VERSION1 is deprecated
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    except AttributeError:
        # paho-mqtt 1.x has no CallbackAPIVersion
        client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    if SSL_MODULE:
        # cafile and url scheme controls TLS usage
        try:
            tls = mqtt_scheme[-1] == 's'
        except (IndexError, TypeError):
            tls = False
        if tls or state.ARGS.cafile is not None:
            if state.ARGS.certfile is not None and state.ARGS.keyfile is not None:
                client.tls_set(state.ARGS.cafile,
                            certfile=state.ARGS.certfile,
                            keyfile=state.ARGS.keyfile,
                            cert_reqs=ssl.CERT_REQUIRED)
            else:
                client.tls_set(state.ARGS.cafile, cert_reqs=ssl.CERT_REQUIRED)
            client.tls_insecure_set(state.ARGS.insecure)
    if mqtt_username is not None and mqtt_password is not None:
        client.username_pw_set(mqtt_username, mqtt_password)
    try:
        client.connect(mqtt_host, mqtt_port, state.ARGS.keepalive)
    except (OSError, ValueError) as err:
        log(ExitCode.MQTT_CONNECTION_ERROR, f"Failed to establish MQTT connection to '{mqtt_host}:{mqtt_port}: {getattr(err, 'strerror', None) or err}'")
    client.loop_start()                    # Start loop to process received messages
    if not wait_for_connect():
        log(ExitCode.MQTT_CONNECTION_ERROR, f"Failed to establish MQTT connection to '{mqtt_host}:{mqtt_port}: Connection timeout'")
    elif conn_rc != mqtt.MQTT_ERR_SUCCESS:
        log(ExitCode.MQTT_CONNECTION_ERROR, f"Failed to establish MQTT connection to '{mqtt_host}:{mqtt_port}: Code {conn_rc} - {mqtt.connack_string(conn_rc)}'")
    client.subscribe(mqtt_maketopic(mqtt_topic, 'stat', cmnd))

    in_hash_md5 = hashlib.md5()

    data = {"Password":tasmota_mqtt_password, "Type":MQTT_FILETYPE}
    if state.ARGS.debug:
        data_dbg = {"Password":HIDDEN_PASSWORD, "Type":MQTT_FILETYPE}
    if not use_base64:
        data["Binary"] = 1
    client.publish(topic_publish, json.dumps(data))
    if state.ARGS.debug:
        print(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')}: client.publish({topic_publish}, {json.dumps(data_dbg)})")

    ack_flag = True
    run_flag = True
    while run_flag:
        if wait_for_ack():                  # We use Ack here
            client.publish(topic_publish, "0")   # Abort any failed download
            if state.ARGS.debug:
                print(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')}: client.publish({topic_publish}, \"0\")")
            run_flag = False
        else:
            if file_md5 == "":               # Request chunk
                client.publish(topic_publish, "?")
                if state.ARGS.debug:
                    print(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')}: client.publish({topic_publish}, \"?\")")
                ack_flag = True
            else:
                run_flag = False

    if not err_flag:
        file_type_name = "Data"
        if file_type == MQTT_FILETYPE:
            file_type_name = "Settings"
        state.ARGS.filesource = file_name
        if state.ARGS.verbose:
            log(msg=f"{file_type_name} downloaded by MQTT as {file_name}", type_=LogType.INFO)
    else:
        log(ExitCode.DOWNLOAD_CONFIG_ERROR, f"Error during MQTT data processing: {err_str}", line=lineno())

    client.disconnect()                    # Disconnect
    client.loop_stop()                     # Stop loop

    return dobj

def push_mqtt(encode_cfg, use_base64=True):
    """
    Upload binary data to a Tasmota host using mqtt

    @param encode_cfg:
        encrypted binary data (bytes/bytearray) of the Tasmota config
    @param use_base64
        optional True if using base64 data transfer, otherwise binary data transfer

    @return
        errorcode, errorstring
        errorcode=0 if success, otherwise mqtt response or exception code
    """
    mqtt_scheme, mqtt_host, mqtt_port, mqtt_topic, mqtt_username, mqtt_password, tasmota_mqtt_password = get_mqtt_parts()

    cmnd = 'FILEUPLOAD'
    topic_publish = mqtt_maketopic(mqtt_topic, 'cmnd', cmnd)

    dobj = encode_cfg

    ack_flag = False
    err_flag = False
    err_str = ""

    file_id = int(time.time()*10000000 % 253) + 2   # id must be between 2 and 254
    file_chunk_size = MQTT_MESSAGE_MAX_SIZE         # Tasmota MQTT max message size

    # The callback for when subscribe message is received
    def on_message(client, userdata, msg):
        nonlocal ack_flag
        nonlocal err_flag
        nonlocal err_str
        nonlocal file_chunk_size

        rcv_code = ""
        rcv_id = 0

        try:
            root = json.loads(msg.payload.decode(STR_CODING))
            if root:
                if "FileUpload" in root:
                    rcv_code = root["FileUpload"]
                    if "Aborted" in rcv_code:
                        err_str ="Aborted"
                        err_flag = True
                        return
                    if "MD5 mismatch" in rcv_code:
                        err_str ="MD5 mismatch"
                        err_flag = True
                        return
                    if "Started" in rcv_code:
                        return
                    if "Error" in rcv_code:
                        if "1" in rcv_code:
                            err_str ="Wrong password"
                        else:
                            if "2" in rcv_code:
                                err_str ="Bad chunk size"
                            else:
                                if "3" in rcv_code:
                                    err_str ="Invalid file type"
                                else:
                                    err_str ="Receive code "+rcv_code
                        err_flag = True
                        return
                if "Command" in root:
                    rcv_code = root["Command"]
                    if rcv_code == "Error":
                        err_str ="Command error"
                        err_flag = True
                        return
                if "Id" in root:
                    rcv_id = root["Id"]
                    if rcv_id == file_id:
                        if "MaxSize" in root:
                            file_chunk_size = root["MaxSize"]
        except (ValueError, TypeError, KeyError):
            pass

        ack_flag = False

    def wait_for_ack():
        nonlocal err_flag
        nonlocal err_str

        timeout = MQTT_TIMEOUT/10
        while ack_flag and not err_flag and timeout > 0:
            time.sleep(0.01)
            timeout = timeout -1

        if 0 == timeout:
            err_str ="Timeout"
            err_flag = True

        return ack_flag

    conn_rc = 0
    conn_flag = False
    def on_connect(client, userdata, flags, rc, properties=None):   # pylint: disable=unused-argument
        # paho-mqtt 1.x: (client, userdata, flags, rc)
        # paho-mqtt >= 2.0 (VERSION2): (client, userdata, flags, reason_code, properties)
        nonlocal conn_rc
        nonlocal conn_flag

        conn_rc = getattr(rc, 'value', rc)     # ReasonCode object (2.x) -> int
        conn_flag = True

    def wait_for_connect():

        timeout = 200
        while not conn_flag and timeout > 0:
            time.sleep(0.01)
            timeout = timeout -1

        return 0 != timeout

    # create a paho MQTT client, compatible with paho-mqtt 1.x and >= 2.0
    try:
        # paho-mqtt >= 2.0 requires the callback API version, VERSION1 is deprecated
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    except AttributeError:
        # paho-mqtt 1.x has no CallbackAPIVersion
        client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    if SSL_MODULE:
        # cafile and url scheme controls TLS usage
        try:
            tls = mqtt_scheme[-1] == 's'
        except (IndexError, TypeError):
            tls = False
        if tls or state.ARGS.cafile is not None:
            if state.ARGS.certfile is not None and state.ARGS.keyfile is not None:
                client.tls_set(state.ARGS.cafile,
                            certfile=state.ARGS.certfile,
                            keyfile=state.ARGS.keyfile,
                            cert_reqs=ssl.CERT_REQUIRED)
            else:
                client.tls_set(state.ARGS.cafile, cert_reqs=ssl.CERT_REQUIRED)
            client.tls_insecure_set(state.ARGS.insecure)
    if mqtt_username is not None and mqtt_password is not None:
        client.username_pw_set(mqtt_username, mqtt_password)
    try:
        client.connect(mqtt_host, mqtt_port, state.ARGS.keepalive)
    except (OSError, ValueError) as err:
        return ExitCode.MQTT_CONNECTION_ERROR, f"MQTT connection: {getattr(err, 'strerror', None) or err}"
    client.loop_start()                    # Start loop to process received messages
    if not wait_for_connect():
        return ExitCode.MQTT_CONNECTION_ERROR, "MQTT connection: Connection timeout"
    elif conn_rc != mqtt.MQTT_ERR_SUCCESS:
        return ExitCode.MQTT_CONNECTION_ERROR, f"MQTT connection: Code {conn_rc} - {mqtt.connack_string(conn_rc)}"
    client.subscribe(mqtt_maketopic(mqtt_topic, 'stat', cmnd))

    client.publish(topic_publish, json.dumps({"Password":tasmota_mqtt_password,
                                              "File":"decode-config.dmp",
                                              "Id":file_id,
                                              "Type":MQTT_FILETYPE,
                                              "Size":len(encode_cfg)
                                            }))

    out_hash_md5 = hashlib.md5()

    ack_flag = True
    run_flag = True
    while run_flag:
        if wait_for_ack():                  # We use Ack here
            client.publish(topic_publish, "0")   # Abort any failed upload
            run_flag = False
        chunk = dobj[:file_chunk_size]
        dobj = dobj[file_chunk_size:]
        if len(chunk):
            out_hash_md5.update(chunk)       # Update hash
            if use_base64:
                base64_encoded_data = base64.b64encode(chunk)
                base64_data = base64_encoded_data.decode(STR_CODING)
                client.publish(topic_publish, json.dumps({"Id":file_id,"Data":base64_data}, separators=(",", ":")))
            else:
                client.publish(topic_publish+"201", chunk)
            ack_flag = True

        else:
            md5_hash = out_hash_md5.hexdigest()
            client.publish(topic_publish, json.dumps({"Id":file_id,"Md5":md5_hash}, separators=(",", ":")))
            run_flag = False

    if not err_flag:
        if state.ARGS.verbose:
            log(msg="Settings uploaded by MQTT", type_=LogType.INFO)
    else:
       return ExitCode.DOWNLOAD_CONFIG_ERROR, f"MQTT data processing error: {err_str}"

    client.disconnect()                    # Disconnect
    client.loop_stop()                     # Stop loop

    return ExitCode.OK, ""
