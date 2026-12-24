"""Behaviour tests for the file, name and transport formatting helpers."""

import struct
import types

import pytest

from decode_config import state
from decode_config.codec import get_templatesizes
from decode_config.constants import BINARYFILE_MAGIC, DEFAULT_PORT_HTTP, DEFAULT_PORT_MQTT
from decode_config.formats import FileType, get_filetype, get_grouplist, get_jsonstr, make_filename
from decode_config.hardware import Esp
from decode_config.net import get_content_type, get_http_parts, get_mqtt_parts, make_url, mask_password
from decode_config.options import Options
from decode_config.tests.support import fielddef
from decode_config.transports.mqtt import mqtt_maketopic


@pytest.fixture
def options(monkeypatch):
    """Options used by the helpers that read the active run options."""

    options = Options()
    monkeypatch.setattr(state, "OPTIONS", options)
    return options


@pytest.mark.parametrize(
    "url, masked",
    [
        ("http://host/cm?user=admin&password=secret", "http://host/cm?user=admin&password=***"),
        ("http://host/cm?PASSWORD=secret", "http://host/cm?PASSWORD=***"),
        ("http://host/cm?password=secret&user=admin", "http://host/cm?password=***&user=admin"),
        ("http://host/cm?password=", "http://host/cm?password=***"),
        ("http://host/cm", "http://host/cm"),
    ],
)
def test_mask_password_hides_the_query_password(url, masked):
    assert mask_password(url) == masked


@pytest.mark.parametrize(
    "host, port, location, url",
    [
        ("10.0.0.1", 80, "", "http://10.0.0.1/"),
        ("10.0.0.1", 8080, "", "http://10.0.0.1:8080/"),
        ("10.0.0.1", 80, "dl", "http://10.0.0.1/dl"),
        ("tasmota", 1883, "cm?cmnd=Status", "http://tasmota:1883/cm?cmnd=Status"),
    ],
)
def test_make_url_builds_the_http_url(host, port, location, url):
    assert make_url(host, port, location) == url


def test_get_content_type_strips_the_parameters():
    response = types.SimpleNamespace(headers={"Content-Type": "Application/JSON; charset=utf-8"})
    assert get_content_type(response) == "application/json"


def test_get_content_type_reports_a_missing_header_as_empty():
    response = types.SimpleNamespace(headers={})
    assert get_content_type(response) == ""


def test_get_filetype_reports_a_missing_file_as_none(tmp_path):
    assert get_filetype(str(tmp_path / "missing.json")) is FileType.FILE_NOT_FOUND


def test_get_filetype_detects_a_json_file(tmp_path):
    path = tmp_path / "config.json"
    path.write_text('{"NAME": "device", "VERSION": "6.7.0.1"}')
    assert get_filetype(str(path)) == FileType.JSON


def test_get_filetype_detects_an_invalid_json_text_file(tmp_path):
    path = tmp_path / "config.json"
    path.write_text("this is not json")
    assert get_filetype(str(path)) == FileType.INVALID_JSON


def test_get_filetype_detects_a_dmp_file_by_size(tmp_path):
    path = tmp_path / "config.dmp"
    path.write_bytes(b"\x00" * get_templatesizes()[0])
    assert get_filetype(str(path)) == FileType.DMP


def test_get_filetype_detects_a_bin_file_by_magic_number(tmp_path):
    path = tmp_path / "config.bin"
    path.write_bytes(struct.pack("<L", BINARYFILE_MAGIC) + b"\x00" * get_templatesizes()[0])
    assert get_filetype(str(path)) == FileType.BIN


def test_get_filetype_detects_binary_data_that_is_not_a_config(tmp_path):
    path = tmp_path / "config.bin"
    path.write_bytes(b"\xff\xfe\x80\x81")
    assert get_filetype(str(path)) == FileType.INVALID_BIN


def test_make_filename_replaces_the_config_placeholders(options):
    configmapping = {
        "header": {"data": {"version": {"id": "0x06070001"}}},
        "friendlyname": ["My Device", "Second Name"],
        "devicename": "dev name",
        "hostname": "ho-st!",
        "mqtt_topic": "top/ic",
    }
    filename = make_filename("@v-@f-@d-@h-@t", None, configmapping)
    assert filename == "./6.7.0.1-My_Device-dev_name-ho_st-top_ic"


def test_make_filename_reads_the_version_without_a_header(options):
    assert make_filename("@v", None, {"version": "0x050A0001"}) == "./5.10.0a"


def test_make_filename_keeps_placeholders_empty_without_config_data(options):
    assert make_filename("@v-@f-@d-@h-@t", None, {}) == "./----"


def test_make_filename_appends_the_filetype_extension(options):
    assert make_filename("backup", FileType.JSON, {}) == "./backup.json"


def test_make_filename_keeps_an_existing_extension(options):
    assert make_filename("backup.dmp", FileType.JSON, {}) == "./backup.dmp"


def test_make_filename_without_extension_option_keeps_the_name(options):
    options.extension = False
    assert make_filename("backup", FileType.JSON, {}) == "./backup"


def test_make_filename_removes_invalid_characters_and_underscores_spaces(options):
    assert make_filename("my name", None, {}) == "./my_name"
    assert make_filename("a?b:c", None, {}) == "./abc"


def test_make_filename_keeps_a_hostname_placeholder_template(options):
    assert make_filename("@h", None, {"hostname": "tasmota_%prefix%"}) == "./tasmota_%prefix%"


def test_make_filename_keeps_an_explicit_directory(options):
    assert make_filename("out/backup", FileType.JSON, {}) == "out/backup.json"


def test_get_grouplist_collects_and_sorts_the_groups():
    setting = {
        "second": fielddef(Esp.ESP82, "L", 0x08, (None, None, ("beta group", "Cmnd"))),
        "first": fielddef(Esp.ESP82, "L", 0x04, (None, None, ("alpha group", "Cmnd"))),
        "plain": fielddef(Esp.ESP82, "L", 0x0C, None),
    }
    assert get_grouplist(setting) == ["Alpha Group", "Beta Group"]


def test_get_grouplist_collects_groups_from_nested_definitions():
    setting = {
        "outer": fielddef(
            Esp.ESP82,
            {"inner": (Esp.ESP82, "L", 0x04, (None, None, ("nested group", "Cmnd")))},
            0,
            None,
        )
    }
    assert get_grouplist(setting) == ["Nested Group"]


def test_get_grouplist_without_groups_is_empty():
    assert get_grouplist({"plain": fielddef(Esp.ESP82, "L", 0x04, None)}) == []


def test_get_jsonstr_keeps_uppercase_top_level_keys():
    mapping = {"NAME": "device", "values": {"a": 1}}
    options = Options(jsonsort=False, jsoncompact=True)
    assert get_jsonstr(mapping, options) == '{"values":{"a":1},"NAME":"device"}'


def test_get_jsonstr_can_drop_the_header():
    mapping = {"header": {"run": 1}, "values": {"a": 1}}
    options = Options(jsonsort=False, jsonheader=False)
    assert get_jsonstr(mapping, options) == '{"values": {"a": 1}}'


def test_get_jsonstr_keeps_the_header_by_default():
    mapping = {"header": {"run": 1}, "values": {"a": 1}}
    options = Options(jsonsort=False)
    assert get_jsonstr(mapping, options) == '{"header": {"run": 1}, "values": {"a": 1}}'


def test_get_jsonstr_sorts_the_lowercase_keys():
    mapping = {"values": {"b": 2, "a": 1}}
    assert get_jsonstr(mapping, Options(jsoncompact=True)) == '{"values":{"a":1,"b":2}}'


def test_get_jsonstr_compact_separators():
    mapping = {"values": {"a": 1}}
    assert get_jsonstr(mapping, Options(jsonsort=False, jsoncompact=True)) == '{"values":{"a":1}}'
    assert get_jsonstr(mapping, Options(jsonsort=False)) == '{"values": {"a": 1}}'


def test_get_jsonstr_indents_when_requested():
    mapping = {"values": {"a": 1}}
    options = Options(jsonsort=False, jsonindent=2)
    assert get_jsonstr(mapping, options) == '{\n  "values": {\n    "a": 1\n  }\n}'


def test_get_jsonstr_does_not_change_the_mapping():
    mapping = {"NAME": "device", "values": {"a": 1}}
    get_jsonstr(mapping, Options(jsonsort=False, jsoncompact=True))
    assert mapping == {"NAME": "device", "values": {"a": 1}}


@pytest.mark.parametrize(
    "topic, prefix, cmnd, result",
    [
        ("devices/tasmota", "stat", "Status 0", "devices/tasmota/STATUS 0"),
        ("devices/tasmota", "cmnd", "Status 0", "devices/tasmota/status 0"),
        ("devices/%prefix%/tasmota", "stat", "Upload", "devices/stat/tasmota/UPLOAD"),
        ("devices/tasmota/", "stat", "Upload", "devices/tasmota/UPLOAD"),
    ],
)
def test_mqtt_maketopic_builds_stat_and_command_topics(topic, prefix, cmnd, result):
    assert mqtt_maketopic(topic, prefix, cmnd) == result


def test_get_http_parts_reads_a_plain_host(options):
    options.source = "10.0.0.1"
    options.port = 8080
    options.username = "admin"
    options.password = "secret"
    assert get_http_parts() == ("http", "10.0.0.1", 8080, "admin", "secret")


def test_get_http_parts_reads_an_url_with_credentials(options):
    options.source = "https://user:pass@tasmota:8443"
    assert get_http_parts() == ("https", "tasmota", 8443, "user", "pass")


def test_get_http_parts_falls_back_to_the_scheme_default_port(options):
    options.source = "http://tasmota"
    assert get_http_parts()[2] == DEFAULT_PORT_HTTP


def test_get_mqtt_parts_reads_an_url_with_topic_and_credentials(options):
    options.source = "mqtts://broker:1884/deep/topic"
    options.fulltopic = "devices/ignored"
    assert get_mqtt_parts()[:4] == ("mqtts", "broker", 1884, "deep/topic")


def test_get_mqtt_parts_uses_the_fulltopic_option_when_the_url_has_none(options):
    options.source = "mqtt://broker"
    options.fulltopic = "devices/tasmota"
    assert get_mqtt_parts()[:4] == ("mqtt", "broker", DEFAULT_PORT_MQTT, "devices/tasmota")
