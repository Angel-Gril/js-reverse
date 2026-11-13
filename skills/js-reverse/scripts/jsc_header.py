#!/usr/bin/env python3
"""Read a V8 cached-data / .jsc header and recover its V8 version hash.

A bytenode or Electron .jsc file is a V8 SerializedCodeData blob. Its header
carries the V8 version hash, source hash, flag hash, snapshot checksum, and
payload length. This script parses those fields and, when asked, brute-forces
the (major, minor, build, patch) tuple that produces the stored version hash.

It reads a header, not bytecode. A version match is a candidate for the d8
build, not proof that the embedder's build flags match.

Usage:
    python scripts/jsc_header.py sample.jsc
    python scripts/jsc_header.py sample.b64 --base64
    python scripts/jsc_header.py sample.jsc --bruteforce
    python scripts/jsc_header.py --version 13.6.233.17
    python scripts/jsc_header.py --selftest
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
import time

MAGIC_MASK = 0xFFFF0000
MAGIC_FAMILY = 0xC0DE0000
MASK32 = 0xFFFFFFFF
MASK64 = (1 << 64) - 1
MURMUR_M = 0xC6A4A7935BD1E995

# One observed Node 24 / V8 13.6.233.17 cached-data header. Header size 32,
# payload length 304, total 336. Used by --selftest only.
SELFTEST_HEADER = bytes.fromhex(
    '8906dec0fa8c33dc01000000f1f63d825cec928f300100000000000000000000'
) + b'\x00' * 304
SELFTEST_VERSION = (13, 6, 233, 17)


def hash_value_unsigned_32(value):
    """V8's 32-bit mix for a size_t on a 64-bit host."""
    value = int(value) & MASK32
    value = (~value + (value << 15)) & MASK32
    value = (value ^ (value >> 12)) & MASK32
    value = (value + (value << 2)) & MASK32
    value = (value ^ (value >> 4)) & MASK32
    value = (value * 2057) & MASK32
    value = (value ^ (value >> 16)) & MASK32
    return value


def hash_combine(seed, value):
    """V8 base::hash_combine on a 64-bit host (MurmurHash-style)."""
    value = (value * MURMUR_M) & MASK64
    value = (value ^ (value >> 47)) & MASK64
    value = (value * MURMUR_M) & MASK64
    seed = (seed ^ value) & MASK64
    seed = (seed * MURMUR_M) & MASK64
    return seed


def version_hash(major, minor, build, patch):
    """Version::Hash() as stored in SerializedCodeData.kVersionHashOffset."""
    seed = 0
    for value in (major, minor, build, patch):
        seed = hash_combine(seed, hash_value_unsigned_32(value))
    return seed & MASK32


def parse_version(text):
    parts = text.strip().split('.')
    if len(parts) not in (3, 4):
        raise ValueError('version must be major.minor.build[.patch]')
    nums = []
    for part in parts:
        if not part.isdigit():
            raise ValueError('non-numeric version component %r' % part)
        nums.append(int(part))
    if len(nums) == 3:
        nums.append(0)
    return tuple(nums)


def looks_like_jsc(raw):
    if len(raw) < 28:
        return False
    magic = struct.unpack_from('<I', raw, 0)[0]
    return (magic & MAGIC_MASK) == MAGIC_FAMILY


def decode_container(raw, force_base64=False):
    """Return (bytes, label); accept raw or base64 text containers."""
    if looks_like_jsc(raw) and not force_base64:
        return raw, 'raw'
    text = raw.decode('ascii', errors='ignore').strip()
    compact = ''.join(text.split())
    alphabet = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=_-')
    if compact and set(compact) <= alphabet:
        import base64
        normalized = compact.replace('-', '+').replace('_', '/')
        normalized += '=' * (-len(normalized) % 4)
        try:
            decoded = base64.b64decode(normalized, validate=True)
        except Exception:
            decoded = b''
        if looks_like_jsc(decoded):
            return decoded, 'base64'
    return raw, 'raw'


def parse_header(raw):
    """Parse both known SerializedCodeData header layouts.

    Classic layout (6 fields): payload length at 16, checksum at 20, header 24.
    Snapshot layout (7 fields): read-only snapshot checksum at 16, payload
    length at 20, checksum at 24, header 28 (32 when 8-byte aligned).
    The layout is chosen by the payload-length/file-size relation, not assumed.
    """
    fields = struct.unpack_from('<7I', raw, 0)
    magic, version, source, flags = fields[:4]
    candidates = []
    for layout, payload_at, checksum_at, sizes in (
        ('classic-6-field', 4, 5, (24, 28)),
        ('snapshot-7-field', 5, 6, (28, 32)),
    ):
        payload = fields[payload_at]
        for size in sizes:
            if len(raw) >= size and len(raw) - size == payload:
                candidates.append((layout, size, payload, fields[checksum_at]))
                break
    if candidates:
        layout, header_size, payload, checksum = candidates[0]
        bounds = 'ok (%d + %d = %d)' % (header_size, payload, len(raw))
    else:
        # Unknown layout: show the modern interpretation but do not claim a
        # bound. A wrong payload length is a wrong header, not a short file.
        layout = 'unknown'
        header_size = 32 if len(raw) >= 32 else 24
        payload = fields[5]
        checksum = fields[6]
        bounds = 'mismatch (%d - %d != %d)' % (len(raw), header_size, payload)
    return {
        'bytes': len(raw),
        'magic': magic,
        'magic_family': magic & MAGIC_MASK == MAGIC_FAMILY,
        'external_reference_size': magic & 0xFFFF,
        'version_hash': version,
        'source_hash': source,
        'flag_hash': flags,
        'read_only_snapshot_checksum': fields[4] if layout == 'snapshot-7-field' else None,
        'payload_length': payload,
        'checksum': checksum,
        'header_size': header_size,
        'header_layout': layout,
        'payload_bounds': bounds,
    }


def brute_force(target, major_range, minor_range, build_range, patch_range, time_limit):
    """Return (candidates, exhausted, searched, elapsed, coverage)."""
    majors = list(range(major_range[0], major_range[1] + 1))
    minors = list(range(minor_range[0], minor_range[1] + 1))
    builds = list(range(build_range[0], build_range[1] + 1))
    patches = list(range(patch_range[0], patch_range[1] + 1))

    # Precompute the 32-bit mix once per component value.
    mix_cache = {}

    def mix(value):
        if value not in mix_cache:
            mix_cache[value] = hash_value_unsigned_32(value)
        return mix_cache[value]

    minor_mix = [mix(v) for v in minors]
    build_mix = [mix(v) for v in builds]
    patch_mix = [mix(v) for v in patches]

    found = []
    searched = 0
    started = time.monotonic()
    exhausted = True
    for major in majors:
        seed_major = hash_combine(0, mix(major))
        for minor, minor_value in zip(minors, minor_mix):
            seed = hash_combine(seed_major, minor_value)
            for build, build_value in zip(builds, build_mix):
                seed3 = hash_combine(seed, build_value)
                for patch, patch_value in zip(patches, patch_mix):
                    final = hash_combine(seed3, patch_value)
                    searched += 1
                    if final & MASK32 == target:
                        found.append((major, minor, build, patch))
                if time_limit and time.monotonic() - started >= time_limit:
                    exhausted = False
                    coverage = {
                        'major': [majors[0], major],
                        'minor': [minors[0], minor],
                        'build': [builds[0], build],
                        'patch': [patches[0], patches[-1]],
                    }
                    return found, exhausted, searched, time.monotonic() - started, coverage
    elapsed = time.monotonic() - started
    coverage = {
        'major': [majors[0], majors[-1]],
        'minor': [minors[0], minors[-1]],
        'build': [builds[0], builds[-1]],
        'patch': [patches[0], patches[-1]],
    }
    return found, exhausted, searched, elapsed, coverage


def selftest():
    digest = version_hash(*SELFTEST_VERSION)
    assert digest == 0xDC338CFA, hex(digest)
    header = parse_header(SELFTEST_HEADER)
    assert header['header_size'] == 32, header
    assert header['payload_length'] == 304, header
    assert header['version_hash'] == digest, header
    print('selftest ok: V8 %s -> version hash 0x%08x' % (
        '.'.join(str(x) for x in SELFTEST_VERSION), digest))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('path', nargs='?', help='.jsc file, base64 container, or - for stdin')
    ap.add_argument('--base64', action='store_true', help='force base64 decoding')
    ap.add_argument('--bruteforce', action='store_true',
                    help='search the bounded version ranges for the stored hash')
    ap.add_argument('--major', nargs=2, type=int, default=(5, 16), metavar=('MIN', 'MAX'),
                    help='inclusive major range (default 5 16)')
    ap.add_argument('--minor', nargs=2, type=int, default=(0, 20), metavar=('MIN', 'MAX'),
                    help='inclusive minor range (default 0 20)')
    ap.add_argument('--build', nargs=2, type=int, default=(0, 500), metavar=('MIN', 'MAX'),
                    help='inclusive build range (default 0 500)')
    ap.add_argument('--patch', nargs=2, type=int, default=(0, 200), metavar=('MIN', 'MAX'),
                    help='inclusive patch range (default 0 200)')
    ap.add_argument('--time-limit', type=float, default=60.0,
                    help='stop brute force after this many seconds (default 60; 0 disables)')
    ap.add_argument('--version', metavar='A.B.C[.D]', help='print the hash of a version tuple')
    ap.add_argument('--json', action='store_true', help='print JSON')
    ap.add_argument('--selftest', action='store_true', help='run the known-header check')
    args = ap.parse_args(argv)

    if args.selftest:
        return selftest()

    if args.version:
        try:
            version = parse_version(args.version)
        except ValueError as exc:
            print('bad version: %s' % exc, file=sys.stderr)
            return 2
        digest = version_hash(*version)
        if args.json:
            print(json.dumps({'version': '.'.join(str(x) for x in version),
                              'version_hash': '0x%08x' % digest}, indent=2))
        else:
            print('%s -> 0x%08x' % ('.'.join(str(x) for x in version), digest))
        return 0

    if not args.path:
        ap.print_help()
        return 2
    try:
        if args.path == '-':
            raw = sys.stdin.buffer.read()
        else:
            with open(args.path, 'rb') as fh:
                raw = fh.read()
    except OSError as exc:
        print('cannot read %s: %s' % (args.path, exc), file=sys.stderr)
        return 2

    payload, container = decode_container(raw, args.base64)
    if not looks_like_jsc(payload):
        print('%s: no V8 cached-data magic (expected the 0xC0DE family)' % args.path,
              file=sys.stderr)
        return 1

    header = parse_header(payload)
    report = {'path': args.path, 'container': container, 'header': header}
    candidates = []
    if args.bruteforce:
        found, exhausted, searched, elapsed, coverage = brute_force(
            header['version_hash'], args.major, args.minor, args.build, args.patch,
            args.time_limit)
        candidates = ['.'.join(str(x) for x in row) for row in found]
        report['bruteforce'] = {
            'candidates': candidates,
            'exhausted': exhausted,
            'searched': searched,
            'seconds': round(elapsed, 3),
            'coverage': coverage,
        }

    if args.json:
        print(json.dumps(report, indent=2))
        return 0

    print('path: %s' % args.path)
    print('container: %s' % container)
    print('bytes: %d, header size: %d, layout: %s' % (
        header['bytes'], header['header_size'], header['header_layout']))
    print('magic: 0x%08x (family ok, external-reference size 0x%04x)' % (
        header['magic'], header['external_reference_size']))
    print('version hash: 0x%08x' % header['version_hash'])
    print('source hash: 0x%08x' % header['source_hash'])
    print('flag hash: 0x%08x' % header['flag_hash'])
    if header['read_only_snapshot_checksum'] is not None:
        print('read-only snapshot checksum: 0x%08x' % header['read_only_snapshot_checksum'])
    print('payload length: %d, checksum: 0x%08x' % (
        header['payload_length'], header['checksum']))
    print('payload bounds: %s' % header['payload_bounds'])
    if args.bruteforce:
        if candidates:
            print('version candidates: %s' % ', '.join(candidates))
        else:
            suffix = '' if report['bruteforce']['exhausted'] else (
                ' (time limit; this is not proof the version is outside the ranges)')
            print('version candidates: none in %d tuples, %.1fs%s' % (
                report['bruteforce']['searched'], report['bruteforce']['seconds'], suffix))
        print('searched: major %s, minor %s, build %s, patch %s' % (
            args.major, args.minor, args.build, args.patch))
    else:
        print('next: run --bruteforce, then use a d8 built for the exact V8 tag')
    return 0


if __name__ == '__main__':
    sys.exit(main())
