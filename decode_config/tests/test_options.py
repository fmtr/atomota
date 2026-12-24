"""Behaviour tests for the run options."""

import pytest

from decode_config.options import Options, SourceKind


@pytest.mark.parametrize(
    "source, kind",
    [
        ("http://tasmota", SourceKind.HTTP),
        ("https://tasmota:8443", SourceKind.HTTP),
        ("mqtt://broker", SourceKind.MQTT),
        ("mqtts://broker:1884/deep/topic", SourceKind.MQTT),
        ("file:///tmp/backup.dmp", SourceKind.FILE),
        ("tasmota.local", SourceKind.HTTP),
    ],
)
def test_source_kind_is_taken_from_the_source_address(source, kind):
    assert Options(source=source).source_kind is kind


def test_source_kind_of_an_existing_file_is_file(tmp_path):
    backup = tmp_path / "backup.dmp"
    backup.write_bytes(b"")
    assert Options(source=str(backup)).source_kind is SourceKind.FILE


def test_source_kind_of_a_missing_file_is_http():
    assert Options(source="no-such-backup.dmp").source_kind is SourceKind.HTTP


def test_source_path_of_a_file_url_is_the_path():
    assert Options(source="file:///tmp/backup.dmp").source_path == "/tmp/backup.dmp"


def test_source_path_of_a_plain_path_is_unchanged():
    assert Options(source="/tmp/backup dmp.dmp").source_path == "/tmp/backup dmp.dmp"


def test_options_defaults():
    options = Options(source="tasmota.local")
    assert options.username == "admin"
    assert options.keepalive == 60
    assert options.jsonsort and options.jsonheader and options.extension
    assert not (options.dryrun or options.forcerestore or options.jsoncompact or options.jsonhidepw or options.insecure)
    assert (options.port, options.password, options.filter, options.jsonindent) == (None, None, None, None)
