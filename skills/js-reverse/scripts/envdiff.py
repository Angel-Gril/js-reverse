#!/usr/bin/env python3
"""Compare a browser environment snapshot with a local emulation snapshot.

The input is two JSON objects (flat or nested). The report separates missing,
extra, and value differences, then ranks keys commonly read by fingerprinting
code. A difference is not a required patch; only an actual SDK read is.

Usage:
    python scripts/envdiff.py browser.json local.json
    python scripts/envdiff.py browser.json local.json --json --max 40
    python scripts/envdiff.py browser.json local.json --fail-on-diff
"""
from __future__ import annotations

import argparse
import json
import sys

PRIORITY = ('userAgent', 'platform', 'vendor', 'languages', 'language', 'webdriver',
            'plugins', 'mimeTypes', 'chrome', 'hardwareConcurrency', 'deviceMemory',
            'screen', 'innerWidth', 'innerHeight', 'devicePixelRatio', 'timezone',
            'canvas', 'webgl', 'audio', 'permissions', 'cookieEnabled')


def flatten(obj, prefix=''):
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            key = prefix + '.' + str(k) if prefix else str(k)
            out.update(flatten(v, key))
    elif isinstance(obj, list):
        out[prefix or '[]'] = obj
    else:
        out[prefix or 'value'] = obj
    return out


def redact(value):
    text = json.dumps(value, ensure_ascii=False, default=str)
    if len(text) > 120:
        return text[:117] + '...'
    return text


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('browser', help='browser snapshot JSON')
    ap.add_argument('local', help='local snapshot JSON')
    ap.add_argument('--json', action='store_true', help='machine-readable report')
    ap.add_argument('--max', type=int, default=80, help='max rows per category')
    ap.add_argument('--fail-on-diff', action='store_true', help='exit 1 on any difference')
    args = ap.parse_args(argv)

    try:
        with open(args.browser, encoding='utf-8') as fh:
            b = flatten(json.load(fh))
        with open(args.local, encoding='utf-8') as fh:
            local = flatten(json.load(fh))
    except (OSError, ValueError) as exc:
        print('cannot read snapshot: %s' % exc, file=sys.stderr)
        return 2

    missing = sorted(set(b) - set(local))
    extra = sorted(set(local) - set(b))
    changed = sorted(k for k in set(b) & set(local) if b[k] != local[k])
    all_keys = missing + extra + changed
    priority = [k for k in all_keys if any(p.lower() in k.lower() for p in PRIORITY)]
    report = {
        'browser_keys': len(b),
        'local_keys': len(local),
        'missing_in_local': missing[:args.max],
        'extra_in_local': extra[:args.max],
        'changed': [{'key': k, 'browser': redact(b[k]), 'local': redact(local[k])}
                    for k in changed[:args.max]],
        'priority_keys': sorted(set(priority)),
        'truncated': {cat: len(v) > args.max for cat, v in
                      (('missing', missing), ('extra', extra), ('changed', changed))},
        'note': 'a difference is a candidate; patch only keys the SDK actually reads',
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print('browser keys: %d, local keys: %d' % (len(b), len(local)))
        print('missing in local (%d): %s' % (len(missing), ', '.join(missing[:20]) or 'none'))
        print('extra in local (%d): %s' % (len(extra), ', '.join(extra[:20]) or 'none'))
        print('changed (%d):' % len(changed))
        for k in changed[:20]:
            print('  %-40s browser=%s local=%s' % (k, redact(b[k]), redact(local[k])))
        if priority:
            print('priority candidates: %s' % ', '.join(sorted(set(priority))[:30]))
        print('note: patch only keys the SDK actually reads; an observed diff is not a server check')
    diff = bool(missing or extra or changed)
    return 1 if (args.fail_on_diff and diff) else 0


if __name__ == '__main__':
    sys.exit(main())
