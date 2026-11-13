#!/usr/bin/env python3
"""Classify a value by shape and test standard hash candidates.

This is a first pass, not proof. It reports encoding, length, entropy, block
alignment, and whether the value equals a standard hash of a supplied plaintext.

Usage:
    python scripts/crypto_id.py e10adc3949ba59abbe56e057f20f883e
    python scripts/crypto_id.py --plain 123456 e10adc3949ba59abbe56e057f20f883e
    python scripts/crypto_id.py --json deadbeef...
"""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
import math
import re
import sys

HEX_RE = re.compile(r'^[0-9a-fA-F]+$')
B64_RE = re.compile(r'^[A-Za-z0-9+/=_-]+$')


def entropy(data):
    if not data:
        return 0.0
    counts = {}
    for b in data:
        counts[b] = counts.get(b, 0) + 1
    total = len(data)
    return -sum((n / total) * math.log2(n / total) for n in counts.values())


def classify(value):
    s = value.strip()
    out = {'value_length': len(s), 'encoding': 'unknown', 'raw_bytes': None,
           'entropy': None, 'block_alignment': {}, 'family': []}
    raw = None
    if HEX_RE.match(s) and len(s) % 2 == 0:
        out['encoding'] = 'hex'
        try:
            raw = bytes.fromhex(s)
        except ValueError:
            raw = None
        if len(s) in (32, 40, 64, 128):
            out['family'].append({32: 'md5-like', 40: 'sha1-like',
                                  64: 'sha256-like', 128: 'sha512-like'}[len(s)])
    elif B64_RE.match(s):
        pad = s + '=' * (-len(s) % 4)
        try:
            raw = base64.urlsafe_b64decode(pad) if ('-' in s or '_' in s) else base64.b64decode(pad)
            out['encoding'] = 'base64url' if ('-' in s or '_' in s) else 'base64'
        except (binascii.Error, ValueError):
            raw = None
        if len(s) % 4 == 0:
            out['family'].append('base64-length')
    elif s.isdigit() and len(s) > 20:
        out['encoding'] = 'decimal'
        out['family'].append('rsa-like')
    else:
        out['family'].append('unknown-or-custom')

    if raw is not None:
        out['raw_bytes'] = len(raw)
        out['entropy'] = round(entropy(raw), 3)
        out['block_alignment'] = {
            '8': len(raw) % 8 == 0,
            '16': len(raw) % 16 == 0,
            '32': len(raw) % 32 == 0,
        }
        if len(raw) % 16 == 0 and len(raw) >= 16:
            out['family'].append('aes-block-like')
        if len(raw) % 8 == 0 and len(raw) >= 8:
            out['family'].append('des-block-like')
    return out


def candidates(plain):
    b = plain.encode('utf-8')
    return {
        'md5': hashlib.md5(b).hexdigest(),
        'sha1': hashlib.sha1(b).hexdigest(),
        'sha256': hashlib.sha256(b).hexdigest(),
        'sha512': hashlib.sha512(b).hexdigest(),
        'md5_base64': base64.b64encode(hashlib.md5(b).digest()).decode(),
        'sha256_base64': base64.b64encode(hashlib.sha256(b).digest()).decode(),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('value', nargs='?', help='value to classify')
    ap.add_argument('--plain', help='known plaintext to hash and compare')
    ap.add_argument('--json', action='store_true', help='machine-readable output')
    args = ap.parse_args(argv)

    if not args.value:
        ap.print_help()
        return 2
    info = classify(args.value)
    if args.plain:
        info['plaintext_candidates'] = candidates(args.plain)
        norm = args.value.strip().lower()
        info['matches'] = [k for k, v in info['plaintext_candidates'].items()
                           if v.lower() == norm]
    if args.json:
        print(json.dumps(info, indent=2))
        return 0

    print('value: %s' % (args.value[:40] + ('...' if len(args.value) > 40 else '')))
    print('encoding: %s' % info['encoding'])
    print('length: %d chars' % info['value_length'])
    if info['raw_bytes'] is not None:
        print('raw bytes: %d, entropy: %.3f' % (info['raw_bytes'], info['entropy']))
        print('block alignment: %s' % ', '.join(k for k, v in info['block_alignment'].items() if v))
    print('family: %s' % ', '.join(info['family']))
    if args.plain:
        print('\nstandard candidates for plaintext %r:' % args.plain)
        for k, v in info['plaintext_candidates'].items():
            print('  %-14s %s' % (k, v))
        print('matches: %s' % (', '.join(info['matches']) or 'none'))
    print('\nnot proof: reproduce with the actual input bytes and a second sample.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
