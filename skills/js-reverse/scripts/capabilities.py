#!/usr/bin/env python3
"""Capability registry for the js-reverse skill.

Each capability is an atom the routes depend on. `doctor.py` resolves these
against the current host; `plan.py` resolves them against an intent. Keeping the
registry in one file means a missing tool has one place to be named, instead of
being discovered halfway through a route.

Usage:
    python scripts/capabilities.py --list
    python scripts/capabilities.py --json
    python scripts/capabilities.py --check python node
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys

CAPABILITIES = {
    'python': {
        'kind': 'runtime',
        'check': 'python3',
        'why': 'all repository scripts and the Python delivery template',
        'next': 'install Python 3.10+',
    },
    'node': {
        'kind': 'runtime',
        'check': 'node',
        'why': 'running extracted JavaScript and the Node delivery template',
        'next': 'install Node.js 18+',
    },
    'browser': {
        'kind': 'runtime',
        'check': ('google-chrome', 'chromium', 'chromium-browser', 'firefox'),
        'why': 'R4/R5/R6 routes and DevTools evidence',
        'next': 'install Chrome/Firefox or use Playwright with a browser',
    },
    'playwright': {
        'kind': 'library',
        'check': 'playwright',
        'why': 'scripted browser evidence',
        'next': 'npm i -D playwright && npx playwright install',
    },
    'curl': {
        'kind': 'tool',
        'check': 'curl',
        'why': 'bounded HTTP probes and transport comparisons',
        'next': 'install curl',
    },
    'd8': {
        'kind': 'tool',
        'check': 'd8',
        'why': 'disassembling V8 cached bytecode; the .jsc route needs a patched build for the target tag',
        'next': 'build d8 at the target V8 tag with loadjsc, or use a prebuilt patched d8',
    },
    'openssl': {
        'kind': 'tool',
        'check': 'openssl',
        'why': 'inspecting keys, certificates, and encodings',
        'next': 'install openssl',
    },
    'pycryptodome': {
        'kind': 'python-package',
        'check': 'Crypto',
        'why': 'AES/DES/RSA/RC4 reproduction in Python',
        'next': 'pip install pycryptodome',
    },
    'cryptography': {
        'kind': 'python-package',
        'check': 'cryptography',
        'why': 'RSA and modern primitives in Python',
        'next': 'pip install cryptography',
    },
    'requests': {
        'kind': 'python-package',
        'check': 'requests',
        'why': 'the Python request template',
        'next': 'pip install requests',
    },
    'babel': {
        'kind': 'node-package',
        'check': '@babel/parser',
        'why': 'AST deobfuscation rewrites',
        'next': 'npm i @babel/parser @babel/traverse @babel/generator @babel/types',
    },
    'jsdom': {
        'kind': 'node-package',
        'check': 'jsdom',
        'why': 'R3 environment emulation',
        'next': 'npm i jsdom',
    },
}


def _check(check):
    names = check if isinstance(check, tuple) else (check,)
    for name in names:
        if name.startswith('@') or name.isidentifier():
            try:
                __import__(name)
                return True, 'import %s' % name
            except Exception:
                pass
        found = shutil.which(name)
        if found:
            return True, found
    return False, 'not found'


def resolve(names=None):
    names = names or list(CAPABILITIES)
    rows = []
    for name in names:
        item = CAPABILITIES.get(name)
        if item is None:
            rows.append({'name': name, 'status': 'unknown', 'why': 'not in registry',
                         'next': 'add it to capabilities.py'})
            continue
        ok, detail = _check(item['check'])
        rows.append({
            'name': name,
            'kind': item['kind'],
            'status': 'available' if ok else 'missing',
            'detail': detail,
            'why': item['why'],
            'next': '' if ok else item['next'],
        })
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--list', action='store_true', help='list known capabilities')
    ap.add_argument('--json', action='store_true', help='machine-readable output')
    ap.add_argument('--check', nargs='+', metavar='NAME', help='check specific capabilities')
    args = ap.parse_args(argv)

    if args.list:
        for name, item in sorted(CAPABILITIES.items()):
            print('%-16s %-14s %s' % (name, item['kind'], item['why']))
        return 0

    rows = resolve(args.check)
    if args.json:
        print(json.dumps(rows, indent=2))
        return 0 if all(r['status'] == 'available' for r in rows) else 1

    for row in rows:
        print('%-16s %-10s %s' % (row['name'], row['status'], row['detail']))
        if row['next']:
            print('%-16s %s' % ('', row['next']))
    return 0 if all(r['status'] == 'available' for r in rows) else 1


if __name__ == '__main__':
    sys.exit(main())
