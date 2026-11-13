import base64
import struct

import jsc_header as jh


def test_version_hash_matches_observed_node_header():
    # Header version hash from a Node 24 / V8 13.6.233.17 cachedData buffer.
    assert jh.version_hash(13, 6, 233, 17) == 0xDC338CFA


def test_parse_snapshot_layout():
    header = jh.parse_header(jh.SELFTEST_HEADER)
    assert header['header_layout'] == 'snapshot-7-field'
    assert header['header_size'] == 32
    assert header['payload_length'] == 304
    assert header['read_only_snapshot_checksum'] == 0x8F92EC5C
    assert header['payload_bounds'].startswith('ok')


def test_parse_classic_layout():
    payload = b'\x00' * 16
    raw = struct.pack('<6I', 0xC0DE0000, 0x11223344, 1, 2, len(payload), 0) + payload
    header = jh.parse_header(raw)
    assert header['header_layout'] == 'classic-6-field'
    assert header['header_size'] == 24
    assert header['payload_length'] == 16
    assert header['read_only_snapshot_checksum'] is None
    assert header['payload_bounds'].startswith('ok')


def test_base64_container():
    raw = base64.b64encode(jh.SELFTEST_HEADER)
    decoded, container = jh.decode_container(raw)
    assert container == 'base64'
    assert decoded == jh.SELFTEST_HEADER


def test_non_jsc_is_rejected():
    assert not jh.looks_like_jsc(b'not a cached data blob' * 2)


def test_bruteforce_finds_known_tuple():
    found, exhausted, searched, _elapsed, coverage = jh.brute_force(
        0xDC338CFA, (13, 13), (6, 6), (233, 233), (0, 20), 10)
    assert found == [(13, 6, 233, 17)]
    assert searched == 21
    assert exhausted
    assert coverage['patch'] == [0, 20]


def test_bruteforce_timeout_is_not_absence():
    found, exhausted, _searched, _elapsed, _coverage = jh.brute_force(
        0xDEADBEEF, (13, 13), (0, 20), (0, 500), (0, 200), 1e-9)
    assert found == []
    assert not exhausted
