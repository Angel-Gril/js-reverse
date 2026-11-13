#!/usr/bin/env python3
"""Diff two captured requests field by field, with values redacted.

This answers the question a single-variable experiment depends on: did only the
claimed field change? It reports added, removed, and changed leaves; values are
replaced by a short hash and length so a private capture can be pasted into a
note.

Usage:
    python scripts/request_audit.py base.json candidate.json
    python scripts/request_audit.py base.json candidate.json --allow x-sign --must-change x-sign
    python scripts/request_audit.py base.json candidate.json --json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys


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


def digest(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str).encode('utf-8')
    return {'len': len(raw), 'sha256_12': hashlib.sha256(raw).hexdigest()[:12]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('base', help='baseline request JSON')
    ap.add_argument('candidate', help='candidate request JSON')
    ap.add_argument('--allow', action='append', default=[], metavar='FIELD',
                    help='field allowed to differ (repeatable)')
    ap.add_argument('--must-change', action='append', default=[], metavar='FIELD',
                    help='field that must differ (repeatable)')
    ap.add_argument('--json', action='store_true', help='machine-readable report')
    args = ap.parse_args(argv)

    try:
        with open(args.base, encoding='utf-8') as fh:
            base = flatten(json.load(fh))
        with open(args.candidate, encoding='utf-8') as fh:
            cand = flatten(json.load(fh))
    except (OSError, ValueError) as exc:
        print('cannot read request: %s' % exc, file=sys.stderr)
        return 2

    added = sorted(set(cand) - set(base))
    removed = sorted(set(base) - set(cand))
    changed = sorted(k for k in set(base) & set(cand) if base[k] != cand[k])
    allow = set(args.allow)
    unexpected = [k for k in added + removed + changed if k not in allow]
    missing_change = [k for k in args.must_change if k not in changed]
    report = {
        'base_fields': len(base),
        'candidate_fields': len(cand),
        'added': added,
        'removed': removed,
        'changed': [{'field': k, 'base': digest(base[k]), 'candidate': digest(cand[k])}
                    for k in changed],
        'allowed': sorted(allow),
        'unexpected': unexpected,
        'must_change_missing': missing_change,
        'single_variable': not unexpected and not missing_change,
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print('added (%d): %s' % (len(added), ', '.join(added) or 'none'))
        print('removed (%d): %s' % (len(removed), ', '.join(removed) or 'none'))
        print('changed (%d):' % len(changed))
        for k in changed:
            print('  %-40s base=%s candidate=%s' % (k, digest(base[k]), digest(cand[k])))
        print('unexpected: %s' % (', '.join(unexpected) or 'none'))
        if args.must_change:
            print('must-change missing: %s' % (', '.join(missing_change) or 'none'))
        print('single variable: %s' % ('yes' if report['single_variable'] else 'NO'))
    return 0 if report['single_variable'] else 1


if __name__ == '__main__':
    sys.exit(main())
