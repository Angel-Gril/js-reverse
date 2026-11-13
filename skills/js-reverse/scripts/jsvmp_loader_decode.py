#!/usr/bin/env python3
"""Decode a jsvmp program literal through the common loader chain.

Many JavaScript VMs ship their bytecode as base64 text whose bytes are varints
of ZigZag-encoded signed integers. This script undoes that chain and prints a
bounded summary; the full integer stream goes to `--out`.

It decodes an encoding, not a VM. It does not claim the integers are opcodes and
does not reconstruct semantics.

Usage:
    python scripts/jsvmp_loader_decode.py --selftest
    python scripts/jsvmp_loader_decode.py "AAECAwQ="
    python scripts/jsvmp_loader_decode.py --input program.b64 --out program.json
    python scripts/jsvmp_loader_decode.py --encoding hex deadbeef
"""
from __future__ import annotations

import argparse
import base64
import binascii
import json
import re
import sys

HEX_RE = re.compile(r'^[0-9a-fA-F]+$')


def zigzag_encode(value):
    return (value << 1) ^ (value >> 63) if value >= 0 else ((-value) << 1) - 1


def zigzag_decode(value):
    return (value >> 1) ^ -(value & 1)


def varint_encode(values):
    out = bytearray()
    for value in values:
        n = zigzag_encode(value)
        while True:
            byte = n & 0x7F
            n >>= 7
            if n:
                out.append(byte | 0x80)
            else:
                out.append(byte)
                break
    return bytes(out)


def varint_decode(data):
    values = []
    n = 0
    shift = 0
    for byte in data:
        n |= (byte & 0x7F) << shift
        if byte & 0x80:
            shift += 7
            if shift > 70:
                raise ValueError('varint is too long (possible desync)')
        else:
            values.append(zigzag_decode(n))
            n = 0
            shift = 0
    if shift:
        raise ValueError('truncated varint at end of input')
    return values


def b64_to_bytes(text):
    clean = re.sub(r'[^A-Za-z0-9+/=_-]', '', text)
    clean = clean.replace('-', '+').replace('_', '/')
    clean += '=' * (-len(clean) % 4)
    return base64.b64decode(clean)


def decode_literal(text, encoding='auto'):
    raw_text = text.strip()
    if encoding == 'auto':
        encoding = 'hex' if HEX_RE.match(raw_text) and len(raw_text) % 2 == 0 else 'base64'
    if encoding == 'hex':
        raw = bytes.fromhex(raw_text)
    else:
        raw = b64_to_bytes(raw_text)
    values = varint_decode(raw)
    return encoding, raw, values


def selftest():
    cases = [-100000, -1000, -1, 0, 1, 127, 128, 300, 2 ** 31 - 1, -2 ** 31]
    encoded = varint_encode(cases)
    decoded = varint_decode(encoded)
    assert decoded == cases, (decoded, cases)
    assert [zigzag_decode(zigzag_encode(x)) for x in cases] == cases
    print('selftest ok: %d values, %d bytes round-tripped' % (len(cases), len(encoded)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('literal', nargs='?', help='base64 or hex program literal')
    ap.add_argument('--input', metavar='PATH', help='read the literal from a file')
    ap.add_argument('--encoding', choices=('auto', 'base64', 'hex'), default='auto')
    ap.add_argument('--out', metavar='PATH', help='write the full integer stream as JSON')
    ap.add_argument('--json', action='store_true', help='print a JSON summary')
    ap.add_argument('--selftest', action='store_true', help='run the round-trip test')
    args = ap.parse_args(argv)

    if args.selftest:
        selftest()
        return 0
    text = args.literal
    if args.input:
        try:
            with open(args.input, encoding='utf-8') as fh:
                text = fh.read()
        except OSError as exc:
            print('cannot read %s: %s' % (args.input, exc), file=sys.stderr)
            return 2
    if not text:
        ap.print_help()
        return 2

    try:
        encoding, raw, values = decode_literal(text, args.encoding)
    except (ValueError, binascii.Error) as exc:
        print('decode failed: %s' % exc, file=sys.stderr)
        return 1

    report = {
        'encoding': encoding,
        'bytes': len(raw),
        'integers': len(values),
        'min': min(values) if values else None,
        'max': max(values) if values else None,
        'first': values[:40],
        'hex_prefix': raw[:40].hex(),
        'note': 'integers are a decoded stream, not yet proven opcodes',
    }
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as fh:
            json.dump({'encoding': encoding, 'values': values}, fh)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print('encoding: %s' % encoding)
        print('bytes: %d, integers: %d' % (len(raw), len(values)))
        print('range: %s .. %s' % (report['min'], report['max']))
        print('first: %s' % ', '.join(str(v) for v in values[:40]))
        print('hex prefix: %s' % report['hex_prefix'])
        print('next: confirm the integer range is plausible for opcodes/operands; decode, do not guess')
        if args.out:
            print('full stream: %s' % args.out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
