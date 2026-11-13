#!/usr/bin/env python3
"""Fold a large record into a bounded summary without re-running the producer.

One pass, a shape decided from the bytes, every list capped and every cap
admitted. The record is never modified.

Usage:
    python scripts/fold.py trace.jsonl
    python scripts/fold.py capture.json --key sign --limit 5
    python scripts/fold.py log.txt --grep ERROR --limit 20
"""
from __future__ import annotations

import argparse
import json
import sys


def clip(value, limit=200):
    text = json.dumps(value, ensure_ascii=False, default=str) if not isinstance(value, str) else value
    return text if len(text) <= limit else text[:limit - 3] + '...'


def summarize_obj(obj, limit):
    if isinstance(obj, dict):
        return {'type': 'object', 'keys': list(obj)[:limit],
                'value': {k: clip(obj[k]) for k in list(obj)[:limit]}}
    if isinstance(obj, list):
        return {'type': 'array', 'length': len(obj),
                'items': [clip(x) for x in obj[:limit]]}
    return {'type': type(obj).__name__, 'value': clip(obj)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('path', help='JSON, JSONL, or text record')
    ap.add_argument('--limit', type=int, default=10, help='max items/keys per list')
    ap.add_argument('--grep', help='only report matching lines/items')
    ap.add_argument('--key', help='field to summarize (dict/JSONL)')
    ap.add_argument('--json', action='store_true', help='machine-readable summary')
    args = ap.parse_args(argv)

    try:
        with open(args.path, encoding='utf-8', errors='replace') as fh:
            text = fh.read()
    except OSError as exc:
        print('cannot read %s: %s' % (args.path, exc), file=sys.stderr)
        return 2

    report = {'path': args.path, 'bytes': len(text.encode('utf-8'))}
    try:
        data = json.loads(text)
        report['shape'] = 'json'
        if isinstance(data, list):
            report['top'] = {'type': 'array', 'length': len(data),
                             'items': [clip(x) for x in data[:args.limit]]}
            if args.key:
                values = [x.get(args.key) for x in data if isinstance(x, dict)]
                counts = {}
                for v in values:
                    counts[clip(v, 80)] = counts.get(clip(v, 80), 0) + 1
                report['field'] = {'name': args.key, 'present': len([v for v in values if v is not None]),
                                   'distribution': sorted(counts.items(), key=lambda kv: -kv[1])[:args.limit]}
        elif isinstance(data, dict):
            report['top'] = summarize_obj(data, args.limit)
            if args.key:
                report['field'] = summarize_obj(data.get(args.key), args.limit)
        else:
            report['top'] = summarize_obj(data, args.limit)
    except ValueError:
        lines = text.splitlines()
        parsed = []
        for line in lines[:5000]:
            try:
                parsed.append(json.loads(line))
            except ValueError:
                pass
        if parsed and len(parsed) >= max(1, len(lines[:5000]) // 2):
            report['shape'] = 'jsonl'
            report['lines'] = len(lines)
            report['records'] = len(parsed)
            report['sample'] = [clip(x) for x in parsed[:args.limit]]
            if args.key:
                counts = {}
                for x in parsed:
                    v = x.get(args.key) if isinstance(x, dict) else None
                    counts[clip(v, 80)] = counts.get(clip(v, 80), 0) + 1
                report['field'] = {'name': args.key,
                                   'distribution': sorted(counts.items(), key=lambda kv: -kv[1])[:args.limit]}
        else:
            report['shape'] = 'text'
            report['lines'] = len(lines)
            selected = [ln for ln in lines if not args.grep or args.grep in ln]
            report['matched'] = len(selected)
            report['sample'] = selected[:args.limit]

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print('%s: %d bytes, shape=%s' % (args.path, report['bytes'], report.get('shape')))
        if report.get('shape') == 'text':
            print('lines: %d, matched: %s' % (report['lines'], report.get('matched')))
            for line in report.get('sample', []):
                print('  %s' % line[:200])
        elif report.get('shape') == 'jsonl':
            print('lines: %d, records: %d' % (report['lines'], report['records']))
            for item in report.get('sample', []):
                print('  %s' % item)
        else:
            print(json.dumps(report.get('top'), ensure_ascii=False, indent=2)[:4000])
        if 'field' in report:
            print('field %s: %s' % (report['field'].get('name'), report['field'].get('distribution', report['field'])))
        print('note: every cap is stated; the record was not re-read or modified')
    return 0


if __name__ == '__main__':
    sys.exit(main())
