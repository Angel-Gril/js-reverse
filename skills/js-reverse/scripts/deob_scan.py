#!/usr/bin/env python3
"""Detect obfuscation families and extract candidate string tables.

This is a detector, not a deobfuscator. It recognises the common structural
signals, extracts string-array literals and decoder wrappers, and writes a
report. It never claims that the output is equivalent to the original.

Usage:
    python scripts/deob_scan.py sample.js
    python scripts/deob_scan.py sample.js --json --out runs/deob.json
    python scripts/deob_scan.py sample.js --extract decoded.txt
"""
from __future__ import annotations

import argparse
import json
import re
import sys

SIGNALS = {
    'obfuscator_io': r'\b_0x[0-9a-fA-F]{2,}\b',
    'string_array': r'(?:var|let|const)\s+([A-Za-z_$][\w$]*)\s*=\s*\[\s*["\'][^\]]{20,}\]',
    'hex_escape': r'(?:\\x[0-9a-fA-F]{2}){3,}',
    'unicode_escape': r'(?:\\u[0-9a-fA-F]{4}){3,}',
    'eval_pack': r'eval\s*\(\s*function\s*\(\s*p\s*,\s*a\s*,\s*c\s*,\s*k',
    'eval_call': r'\beval\s*\(',
    'function_ctor': r'new\s+Function\s*\(',
    'dispatcher': r'while\s*\(\s*(?:true|1)\s*\)[\s\S]{0,500}?switch\s*\(',
    'big_numeric_array': r'\[\s*(?:-?\d+\s*,\s*){200,}',
    'jsfuck': r'[\[\]!+]{20,}',
    'aaencode': r'[\uff9f\u03c9\u3099\u309a]{2,}',
    'proxy': r'new\s+Proxy\s*\(',
    'debugger': r'\bdebugger\b',
}
LIBRARIES = {
    'CryptoJS': r'\bCryptoJS\b',
    'JSEncrypt': r'\bJSEncrypt\b',
    'forge': r'\bforge\b',
    'webpack': r'__webpack_require__',
    'wasm': r'WebAssembly',
}


def read(path):
    with open(path, 'rb') as fh:
        raw = fh.read()
    for enc in ('utf-8', 'utf-8-sig', 'latin-1'):
        try:
            return raw, raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return raw, raw.decode('utf-8', errors='replace')


def decode_js_escapes(s):
    def repl(m):
        body = m.group(1)
        try:
            return bytes.fromhex(body).decode('latin-1')
        except ValueError:
            return m.group(0)

    s = re.sub(r'\\x([0-9a-fA-F]{2})', repl, s)
    s = re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), s)
    return s.replace('\\n', '\n').replace('\\t', '\t').replace("\\'", "'").replace('\\"', '"')


def find_arrays(text):
    out = []
    for m in re.finditer(r'(?:var|let|const)\s+([A-Za-z_$][\w$]*)\s*=\s*\[([^\]]{20,})\]', text):
        name, body = m.group(1), m.group(2)
        strings = re.findall(r'["\']((?:\\.|[^"\']){1,200})["\']', body)
        if len(strings) < 3:
            continue
        decoded = [decode_js_escapes(x) for x in strings]
        out.append({'name': name, 'count': len(decoded),
                    'sample': decoded[:20]})
    return out


def family(text, counts):
    if counts.get('big_numeric_array') or (counts.get('dispatcher') and counts.get('obfuscator_io', 0) > 100):
        return 'jsvmp-or-bytecode-vm'
    if counts.get('eval_pack'):
        return 'packer (eval/function)'
    if counts.get('aaencode'):
        return 'aaencode'
    if counts.get('jsfuck'):
        return 'jsfuck-like'
    if counts.get('dispatcher'):
        return 'control-flow-flattening'
    if counts.get('string_array') or counts.get('obfuscator_io'):
        return 'string-array-obfuscation'
    if counts.get('hex_escape') or counts.get('unicode_escape'):
        return 'encoded-strings'
    return 'plain-or-minified'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('path', help='JavaScript file')
    ap.add_argument('--json', action='store_true', help='machine-readable report')
    ap.add_argument('--out', metavar='PATH', help='write the full report as JSON')
    ap.add_argument('--extract', metavar='PATH', help='write decoded string arrays as text')
    args = ap.parse_args(argv)

    try:
        raw, text = read(args.path)
    except OSError as exc:
        print('cannot read %s: %s' % (args.path, exc), file=sys.stderr)
        return 2

    counts = {name: len(re.findall(pat, text, re.I))
              for name, pat in {**SIGNALS, **LIBRARIES}.items()}
    arrays = find_arrays(text)
    report = {
        'path': args.path,
        'bytes': len(raw),
        'lines': len(text.splitlines()),
        'family': family(text, counts),
        'counts': counts,
        'arrays': arrays[:20],
        'array_count': len(arrays),
        'note': 'detector only; a rewrite must be re-parsed and behaviourally verified',
    }
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as fh:
            json.dump(report, fh, indent=2)
    if args.extract:
        with open(args.extract, 'w', encoding='utf-8') as fh:
            for arr in arrays:
                fh.write('# %s (%d)\n' % (arr['name'], arr['count']))
                for s in arr['sample']:
                    fh.write(s + '\n')
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print('%s' % args.path)
        print('  family: %s' % report['family'])
        print('  signals: %s' % ', '.join('%s=%d' % (k, v) for k, v in sorted(counts.items()) if v))
        print('  string arrays: %d' % len(arrays))
        for arr in arrays[:5]:
            print('    %s: %d strings, e.g. %s' % (arr['name'], arr['count'],
                                                   ', '.join(repr(x) for x in arr['sample'][:4])))
        print('  next: %s' % ('references/jsvmp.md' if report['family'].startswith('jsvmp')
                              else 'references/obfuscation-and-ast.md'))
        if args.out:
            print('  report: %s' % args.out)
        if args.extract:
            print('  strings: %s' % args.extract)
    return 0


if __name__ == '__main__':
    sys.exit(main())
