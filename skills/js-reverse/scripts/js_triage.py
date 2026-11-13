#!/usr/bin/env python3
"""Triage a JavaScript file, bundle, or directory of page scripts.

The output is a map, not a verdict: hashes and sizes, library fingerprints,
endpoint/parameter candidates, crypto calls, obfuscation signals, and VMP
signals. A V8 cached-data blob (`.jsc`) is reported as a container and routed
to the JSC reference instead of being scanned as text. Every hit is capped in
the summary; the complete record goes to `--out` and is reported.

Usage:
    python scripts/js_triage.py bundle.js
    python scripts/js_triage.py page-scripts/ --out runs/triage --json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys

LIBRARIES = {
    'CryptoJS': r'\bCryptoJS\b',
    'JSEncrypt': r'\bJSEncrypt\b',
    'node-forge': r'\bforge\b',
    'axios': r'\baxios\b',
    'jQuery': r'\$\s*\(|jQuery',
    'webpack': r'__webpack_require__|webpackChunk',
    'Vite': r'__vite__|import\.meta',
    'React': r'\bReact\b|createElement',
    'Vue': r'\bVue\b|__vue__',
    'wasm': r'WebAssembly|instantiateStreaming|\.wasm',
}
CRYPTO = {
    'hash': r'createHash|md5|sha1|sha256|sha512',
    'hmac': r'createHmac|\bhmac\b',
    'aes': r'AES\.(?:encrypt|decrypt)|aes-\d+-|MODE_CBC|MODE_ECB',
    'rsa': r'JSEncrypt|setPublicKey|RSA|publicKey',
    'subtle': r'crypto\.subtle|SubtleCrypto|digest\(',
    'base64': r'\bbtoa\b|\batob\b',
}
SIGNALS = {
    'string_array': r'\b_0x[0-9a-fA-F]+\b',
    'hex_escape': r'(?:\\x[0-9a-fA-F]{2}){3,}',
    'unicode_escape': r'(?:\\u[0-9a-fA-F]{4}){3,}',
    'eval_pack': r'eval\s*\(\s*function\s*\(\s*p\s*,\s*a\s*,\s*c\s*,\s*k',
    'dynamic_code': r'\beval\s*\(|new\s+Function\s*\(',
    'dispatcher': r'while\s*\(\s*true\s*\)[\s\S]{0,400}?switch\s*\(',
    'big_numeric_array': r'\[\s*(?:\d+\s*,\s*){200,}',
    'debugger': r'\bdebugger\b',
    'proxy': r'new\s+Proxy\s*\(',
}
V8_MAGIC_MASK = 0xFFFF0000
V8_MAGIC_FAMILY = 0xC0DE0000
URL_RE = re.compile(r'https?://[^\s"\']+|(?<!\w)/(?:api|v\d|rest|graphql)/[^\s"\']+')
PARAM_RE = re.compile(r'["\'](sign|token|nonce|timestamp|ts|m|data|pwd|password|key|iv|salt|secret)["\']\s*[:=]', re.I)
NUM_ARRAY_RE = re.compile(r'\[\s*((?:-?\d+\s*,\s*){200,})-?\d+\s*\]')
FUNC_RE = re.compile(r'function\s+([A-Za-z_$][\w$]*)\s*\(|([A-Za-z_$][\w$]*)\s*=\s*function\s*\(')


def read_text(path):
    with open(path, 'rb') as fh:
        raw = fh.read()
    for enc in ('utf-8', 'utf-8-sig', 'latin-1'):
        try:
            return raw, raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw, raw.decode('utf-8', errors='replace')


def looks_like_v8_cached_data(raw):
    if len(raw) < 28:
        return False
    magic = int.from_bytes(raw[:4], 'little')
    return (magic & V8_MAGIC_MASK) == V8_MAGIC_FAMILY


def analyse(path, text, raw):
    if looks_like_v8_cached_data(raw):
        magic = int.from_bytes(raw[:4], 'little')
        return {
            'path': path,
            'bytes': len(raw),
            'sha256': hashlib.sha256(raw).hexdigest(),
            'lines': 0,
            'max_line': 0,
            'minified': False,
            'container': 'v8-cached-data',
            'magic': '0x%08x' % magic,
            'counts': {'v8_cached_data': 1},
            'samples': {'url': [], 'param': [], 'function': []},
            'obfuscation_score': 0,
            'vmp_score': 0,
        }
    counts = {}
    samples = {}
    for name, pat in {**LIBRARIES, **CRYPTO, **SIGNALS}.items():
        hits = re.findall(pat, text, re.I if name in ('CryptoJS', 'jQuery', 'React', 'Vue') else 0)
        counts[name] = len(hits)
    for name, pat in {'url': URL_RE, 'param': PARAM_RE, 'function': FUNC_RE}.items():
        found = re.findall(pat, text)
        counts[name] = len(found)
        samples[name] = list(dict.fromkeys(
            [x if isinstance(x, str) else next((y for y in x if y), '') for x in found]))[:10]
    max_line = max((len(line) for line in text.splitlines()), default=0)
    obf = sum(1 for k in ('string_array', 'hex_escape', 'unicode_escape', 'eval_pack',
                          'dynamic_code', 'dispatcher') if counts.get(k, 0) > 0)
    vmp = 0
    if counts.get('dispatcher', 0):
        vmp += 2
    if NUM_ARRAY_RE.search(text):
        vmp += 3
    if 'string_array' in counts and counts['string_array'] > 100:
        vmp += 1
    return {
        'path': path,
        'bytes': len(raw),
        'sha256': hashlib.sha256(raw).hexdigest(),
        'lines': len(text.splitlines()),
        'max_line': max_line,
        'minified': max_line > 1000 and len(text.splitlines()) < 50,
        'counts': counts,
        'samples': samples,
        'obfuscation_score': obf,
        'vmp_score': vmp,
    }


def next_step(row):
    if row['counts'].get('v8_cached_data'):
        return 'references/jsc-and-v8-bytecode.md — parse the header and recover the V8 tag first'
    if row['vmp_score'] >= 3:
        return 'references/jsvmp.md — bytecode/dispatcher signals; trace I/O first'
    if row['counts'].get('dispatcher') or row['counts'].get('eval_pack'):
        return 'references/obfuscation-and-ast.md — packed/flattened code before reading'
    if row['counts'].get('wasm'):
        return 'references/wasm.md — locate exports and wrapper glue'
    if row['counts'].get('webpack'):
        return 'references/bundles-and-webpack.md — module table and chunk loading'
    if any(row['counts'].get(k) for k in ('aes', 'rsa', 'hash', 'hmac')):
        return 'references/crypto-and-encoding.md — identify the primitive and input string'
    return 'references/recon.md — capture the request and locate the setter'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('paths', nargs='+', help='files or directories')
    ap.add_argument('--out', metavar='DIR', help='write the complete JSON record here')
    ap.add_argument('--json', action='store_true', help='print JSON instead of the summary')
    ap.add_argument('--max-hits', type=int, default=10, help='max samples per category')
    args = ap.parse_args(argv)

    files = []
    for p in args.paths:
        if os.path.isdir(p):
            for root, _, names in os.walk(p):
                for n in names:
                    if n.lower().endswith(('.js', '.mjs', '.cjs', '.html', '.txt', '.jsc')):
                        files.append(os.path.join(root, n))
        else:
            files.append(p)
    if not files:
        print('no input files', file=sys.stderr)
        return 2

    rows = []
    for path in files:
        try:
            raw, text = read_text(path)
        except OSError as exc:
            rows.append({'path': path, 'error': str(exc)})
            continue
        rows.append(analyse(path, text, raw))
        for key in ('url', 'param', 'function'):
            if key in rows[-1]['samples']:
                rows[-1]['samples'][key] = rows[-1]['samples'][key][:args.max_hits]

    report = {'files': rows}
    if args.out:
        os.makedirs(args.out, exist_ok=True)
        target = os.path.join(args.out, 'js_triage.json')
        with open(target, 'w', encoding='utf-8') as fh:
            json.dump(report, fh, indent=2)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for row in rows:
            if 'error' in row:
                print('FAIL %s: %s' % (row['path'], row['error']))
                continue
            print('\n%s' % row['path'])
            print('  bytes %d  lines %d  sha256 %s' % (row['bytes'], row['lines'], row['sha256'][:16]))
            if row['minified']:
                print('  shape: minified/single-line')
            signals = {k: v for k, v in row['counts'].items() if v}
            print('  signals: %s' % (', '.join('%s=%d' % (k, v) for k, v in sorted(signals.items())) or 'none'))
            if row['samples']['url']:
                print('  urls: %s' % ', '.join(row['samples']['url'][:5]))
            if row['samples']['param']:
                print('  params: %s' % ', '.join(row['samples']['param'][:8]))
            print('  next: %s' % next_step(row))
        if args.out:
            print('\nfull record: %s' % os.path.join(args.out, 'js_triage.json'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
