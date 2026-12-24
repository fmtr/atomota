"""Behaviour tests for the Unishox compression used by Tasmota rules."""

import pytest

from decode_config.constants import STR_CODING
from decode_config.unishox import Unishox


@pytest.fixture
def unishox():
    """A single Unishox codec instance."""
    return Unishox()


def compress(unishox, text, buffer_size=None):
    """Compress text and report the codec return value plus the produced bytes."""
    source = text.encode(STR_CODING)
    size = buffer_size or len(source) * 2 + 8
    destination = bytearray(size)
    written = unishox.compress(source, len(source), destination, size)
    if written < 0:
        return written, b""
    return written, bytes(destination[:written])


def decompress(unishox, data, buffer_size=512):
    """Decompress data and report the codec return value plus the decoded text."""
    destination = bytearray(buffer_size)
    written = unishox.decompress(data, len(data), destination, buffer_size)
    if written < 0:
        return written, ""
    return written, bytes(destination[:written]).decode(STR_CODING)


RULE = "on button1#state do power1 toggle end"


@pytest.mark.parametrize(
    "text",
    [
        "a",
        "hello world",
        RULE,
        "UPPER CASE Words MIXED",
        "line1\nline2\tindented",
        "digits 0123456789",
        "punctuation .,:;-/+()$@#:^*\"{}[]=%'>&_!\\|~`",
        "accents é è ü",
    ],
)
def test_compressed_text_decompresses_to_the_original(unishox, text):
    _, compressed = compress(unishox, text)
    _, restored = decompress(unishox, compressed)
    assert restored == text


def test_compress_reports_the_number_of_written_bytes(unishox):
    written, compressed = compress(unishox, RULE)
    assert written == len(compressed) > 0


def test_decompress_reports_the_number_of_written_bytes(unishox):
    _, compressed = compress(unishox, RULE)
    written, restored = decompress(unishox, compressed)
    assert written == len(restored.encode(STR_CODING)) > 0


def test_a_repetitive_rule_becomes_shorter(unishox):
    text = RULE * 10
    written, compressed = compress(unishox, text)
    assert written < len(text.encode(STR_CODING))
    _, restored = decompress(unishox, compressed)
    assert restored == text


def test_an_empty_text_compresses_to_nothing(unishox):
    written, compressed = compress(unishox, "")
    assert written == 0
    assert compressed == b""
    assert decompress(unishox, compressed) == (0, "")


def test_compress_reports_overflow_when_the_buffer_is_too_small(unishox):
    text = RULE * 10
    written, compressed = compress(unishox, text, buffer_size=8)
    assert written == -1
    assert compressed == b""


def test_decompress_reports_overflow_when_the_buffer_is_too_small(unishox):
    _, compressed = compress(unishox, RULE)
    assert decompress(unishox, compressed, buffer_size=4)[0] == -1


def test_decompress_stops_at_the_terminator_before_trailing_garbage(unishox):
    _, compressed = compress(unishox, RULE)
    _, restored = decompress(unishox, compressed + b"\xff" * 32)
    assert restored == RULE


def test_decompress_of_truncated_data_returns_a_partial_prefix(unishox):
    _, compressed = compress(unishox, RULE * 10)
    truncated = compressed[: len(compressed) // 2]
    _, restored = decompress(unishox, truncated)
    assert restored
    assert (RULE * 10).startswith(restored)
