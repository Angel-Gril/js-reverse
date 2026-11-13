import pytest
import jsvmp_loader_decode as jd


def test_roundtrip():
    values = [-1000, -1, 0, 1, 127, 128, 300]
    encoded = jd.varint_encode(values)
    assert jd.varint_decode(encoded) == values


def test_hex_literal():
    values = [1, 2, 3]
    raw = jd.varint_encode(values)
    encoding, _, decoded = jd.decode_literal(raw.hex(), 'hex')
    assert encoding == 'hex'
    assert decoded == values


def test_truncated_varint():
    with pytest.raises(ValueError):
        jd.varint_decode(b'\x80')
