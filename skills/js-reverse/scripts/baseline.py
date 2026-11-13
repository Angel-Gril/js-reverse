#!/usr/bin/env python3
"""Create or check a version baseline for SDK files and fixtures.

A filename is not an identity. This records SHA-256, byte size, and explicit
identity labels (public version, protocol marker, implementation revision) so a
later session can tell what changed.

Usage:
    python scripts/baseline.py create --root . --files sdk/app.js --identity sdk_public=1.2.3
    python scripts/baseline.py check --root . --manifest baseline.json
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import sys

DEFAULT = '.js-reverse-baseline.json'


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def make_manifest(root, files, identity):
    rows = []
    for rel in files:
        path = os.path.join(root, rel) if not os.path.isabs(rel) else rel
        if not os.path.isfile(path):
            raise FileNotFoundError(rel)
        rows.append({
            'path': os.path.relpath(path, root).replace(os.sep, '/'),
            'bytes': os.path.getsize(path),
            'sha256': sha256(path),
        })
    return {
        'schema': 'js-reverse/baseline',
        'version': 1,
        'created_utc': _dt.datetime.now(_dt.timezone.utc).isoformat(timespec='seconds'),
        'identity': identity,
        'files': rows,
    }


def check_manifest(root, manifest):
    problems = []
    for row in manifest.get('files', []):
        path = os.path.join(root, row['path'])
        if not os.path.isfile(path):
            problems.append('missing: %s' % row['path'])
            continue
        got = sha256(path)
        if got != row['sha256']:
            problems.append('changed: %s (%s -> %s)' % (row['path'], row['sha256'][:12], got[:12]))
        if os.path.getsize(path) != row.get('bytes'):
            problems.append('size changed: %s' % row['path'])
    return problems


def parse_identity(items):
    out = {}
    for item in items or []:
        if '=' not in item:
            raise ValueError('identity must be key=value: %r' % item)
        k, v = item.split('=', 1)
        out[k] = v
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('create', help='create a baseline')
    c.add_argument('--root', default='.')
    c.add_argument('--files', nargs='+', required=True)
    c.add_argument('--identity', action='append', default=[], metavar='K=V')
    c.add_argument('--manifest', default=DEFAULT)
    c.add_argument('--force', action='store_true', help='overwrite an existing manifest')
    k = sub.add_parser('check', help='check an existing baseline')
    k.add_argument('--root', default='.')
    k.add_argument('--manifest', default=DEFAULT)
    k.add_argument('--json', action='store_true')
    args = ap.parse_args(argv)

    if args.cmd == 'create':
        target = os.path.join(args.root, args.manifest) if not os.path.isabs(args.manifest) else args.manifest
        if os.path.exists(target) and not args.force:
            print('refusing to overwrite %s (use --force)' % target, file=sys.stderr)
            return 2
        try:
            manifest = make_manifest(args.root, args.files, parse_identity(args.identity))
        except (OSError, ValueError) as exc:
            print('cannot create baseline: %s' % exc, file=sys.stderr)
            return 2
        with open(target, 'w', encoding='utf-8') as fh:
            json.dump(manifest, fh, indent=2)
        print('wrote %s (%d files)' % (target, len(manifest['files'])))
        for row in manifest['files']:
            print('  %s  %s' % (row['sha256'][:16], row['path']))
        return 0

    try:
        with open(args.manifest if os.path.isabs(args.manifest)
                  else os.path.join(args.root, args.manifest), encoding='utf-8') as fh:
            manifest = json.load(fh)
    except (OSError, ValueError) as exc:
        print('cannot read manifest: %s' % exc, file=sys.stderr)
        return 2
    problems = check_manifest(args.root, manifest)
    if args.json:
        print(json.dumps({'manifest': args.manifest, 'problems': problems}, indent=2))
    else:
        print('manifest: %s' % args.manifest)
        print('identity: %s' % json.dumps(manifest.get('identity', {}), ensure_ascii=False))
        for p in problems:
            print('  FAIL %s' % p)
        if not problems:
            print('  ok: %d files match' % len(manifest.get('files', [])))
    return 0 if not problems else 1


if __name__ == '__main__':
    sys.exit(main())
