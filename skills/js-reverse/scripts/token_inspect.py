#!/usr/bin/env python3
"""Inspect a batch of opaque tokens: envelope, length, entropy, variability.

The goal is to separate the stable envelope from the variable part before trying
to reproduce every byte. Works on base64, base64url, and hex samples.

Usage:
    python scripts/token_inspect.py samples.txt
    python scripts/token_inspect.py samples.txt --encoding base64 --xor-align
    python scripts/token_inspect.py --json samples.txt
"""
from __future__ import annotations

import argparse
import base64
import binascii
import json
import math
import re
import sys

HEX_RE = re.compile(r'^[0-9a-fA-F]+$')


def read_samples(path):
    if path == '-':
        data = sys.stdin.read()
    else:
        with open(path, encoding='utf-8') as fh:
            data = fh.read()
    return [line.strip() for line in data.splitlines() if line.strip() and not line.startswith('#')]


def decode(s, encoding):
    if encoding == 'hex':
        return bytes.fromhex(s)
    pad = s + '=' * (-len(s) % 4)
    if '-' in s or '_' in s:
        return base64.urlsafe_b64decode(pad)
    return base64.b64decode(pad)


def entropy(data):
    if not data:
        return 0.0
    counts = {}
    for b in data:
        counts[b] = counts.get(b, 0) + 1
    n = len(data)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def common_prefix(items):
    if not items:
        return 0
    first = items[0]
    for i, b in enumerate(first):
        if any(len(x) <= i or x[i] != b for x in items):
            return i
    return len(first)


def common_suffix(items, prefix_len):
    if not items:
        return 0
    first = items[0]
    limit = min(len(first), min(len(x) for x in items)) - prefix_len
    n = 0
    while n < limit and all(x[-1 - n] == first[-1 - n] for x in items):
        n += 1
    return n


def variability(items, start, end):
    width = max((len(x) for x in items), default=0)
    rows = []
    for i in range(start, max(start, min(end, width))):
        values = {x[i] for x in items if i < len(x)}
        rows.append({'offset': i, 'distinct': len(values)})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('path', nargs='?', default='-', help='samples file (one per line) or -')
    ap.add_argument('--encoding', choices=('auto', 'base64', 'hex'), default='auto')
    ap.add_argument('--xor-align', action='store_true', help='report XOR-aligned variability')
    ap.add_argument('--json', action='store_true', help='machine-readable report')
    args = ap.parse_args(argv)

    samples = read_samples(args.path)
    if not samples:
        print('no samples', file=sys.stderr)
        return 2

    encoding = args.encoding
    if encoding == 'auto':
        encoding = 'hex' if all(HEX_RE.match(s) and len(s) % 2 == 0 for s in samples) else 'base64'
    decoded = []
    errors = []
    for s in samples:
        try:
            decoded.append(decode(s, encoding))
        except (binascii.Error, ValueError) as exc:
            errors.append({'sample': s[:40], 'error': str(exc)})

    prefix = common_prefix(decoded)
    suffix = common_suffix(decoded, prefix)
    var_start = prefix
    var_end = max((len(x) for x in decoded), default=0) - suffix
    rows = variability(decoded, var_start, var_end)
    report = {
        'samples': len(samples),
        'encoding': encoding,
        'lengths': sorted({len(x) for x in decoded}),
        'common_prefix_hex': decoded[0][:prefix].hex() if decoded else '',
        'common_suffix_hex': decoded[0][len(decoded[0]) - suffix:].hex() if decoded and suffix else '',
        'variable_start': var_start,
        'variable_end': var_end,
        'entropy': [round(entropy(x), 3) for x in decoded],
        'position_variability': rows,
        'errors': errors,
        'note': 'a stable prefix/suffix is an envelope, not proof of encryption or signing',
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print('samples: %d, encoding: %s' % (len(samples), encoding))
        print('lengths: %s' % report['lengths'])
        print('common prefix: %d bytes (%s)' % (prefix, report['common_prefix_hex'][:64]))
        print('common suffix: %d bytes (%s)' % (suffix, report['common_suffix_hex'][:64]))
        print('variable window: [%d, %d)' % (var_start, var_end))
        if rows:
            print('variability: ' + ', '.join('%d:%d' % (r['offset'], r['distinct']) for r in rows[:40]))
        if errors:
            print('decode errors: %d' % len(errors))
        print('note: stable envelope != encryption/signature proof; compare business acceptance')
    return 0


if __name__ == '__main__':
    sys.exit(main())
