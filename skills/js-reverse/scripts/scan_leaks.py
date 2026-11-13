#!/usr/bin/env python3
"""Leak scan for the tracked surface: find target identity before publishing.

The check is heuristic. A finding means "a human should look at this line", not
"this is definitely a secret". Placeholders, example hosts, RFC 5737 address
ranges, and documented tool names are exempt.

Usage:
    python scripts/scan_leaks.py
    python scripts/scan_leaks.py --root . --fail-on any
    python scripts/scan_leaks.py --files-from tracked.txt --json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

RULES = [
    ('token', 'certain', re.compile(r'(?i)\b(?:authorization|x-api-key|api[_-]?key|access[_-]?token)\s*[:=]\s*["\']?([A-Za-z0-9_\-.]{16,})')),
    ('cookie', 'strong', re.compile(r'(?i)(?:set-cookie\s*:|document\.cookie\s*=|cookie\s*:)\s*["\']?([A-Za-z0-9._%\-]{20,})')),
    ('private-key', 'certain', re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')),
    ('aws-key', 'certain', re.compile(r'\bAKIA[0-9A-Z]{16}\b')),
    ('github-token', 'certain', re.compile(r'\bgh[pousr]_[A-Za-z0-9]{20,}\b')),
    ('long-hex', 'weak', re.compile(r'(?i)\b(?:sign|token|secret|key|iv|salt)\b["\']?\s*[:=]\s*["\']?([0-9a-f]{32,})')),
    ('email', 'weak', re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')),
    ('private-ip', 'weak', re.compile(r'\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b')),
]
EXEMPT_HOSTS = ('example.invalid', 'example.com', 'localhost', '127.0.0.1',
                '192.0.2.', '198.51.100.', '203.0.113.')
EXEMPT_VALUES = ('replace-me', '<', '...', 'xxxx', 'your_', 'test')
SKIP_DIRS = {'.git', '__pycache__', 'node_modules', 'tools', '.mypy_cache', '.pytest_cache'}


def text_files(root, files_from=None):
    if files_from:
        with open(files_from, encoding='utf-8') as fh:
            for line in fh:
                rel = line.strip()
                if rel:
                    yield os.path.join(root, rel)
        return
    for dirpath, dirnames, names in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith('.')]
        for name in names:
            if name.lower().endswith(('.md', '.py', '.js', '.json', '.yml', '.yaml', '.txt', '.html')):
                yield os.path.join(dirpath, name)


def exempt(line, value):
    low = line.lower()
    if any(h in low for h in EXEMPT_HOSTS):
        return True
    return any(v in value.lower() for v in EXEMPT_VALUES)


def scan(root, files_from, max_hits):
    findings = []
    for path in text_files(root, files_from):
        try:
            with open(path, encoding='utf-8', errors='replace') as fh:
                lines = fh.readlines()
        except OSError:
            continue
        rel = os.path.relpath(path, root).replace(os.sep, '/')
        if rel.endswith('scan_leaks.py'):
            continue
        for lineno, line in enumerate(lines, 1):
            for category, strength, pat in RULES:
                for m in pat.finditer(line):
                    value = m.group(1) if m.groups() else m.group(0)
                    if exempt(line, value):
                        continue
                    findings.append({
                        'file': rel, 'line': lineno, 'column': m.start() + 1,
                        'category': category, 'strength': strength,
                        'match': value[:80],
                        'context': line.strip()[:160],
                    })
                    if len(findings) >= max_hits:
                        return findings
    return findings


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument('--files-from', metavar='PATH', help='one relative path per line')
    ap.add_argument('--max', type=int, default=100)
    ap.add_argument('--fail-on', choices=('strong', 'any'), default='strong')
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args(argv)

    findings = scan(args.root, args.files_from, args.max)
    strong = [f for f in findings if f['strength'] in ('strong', 'certain')]
    if args.json:
        print(json.dumps(findings, indent=2))
    else:
        for f in findings:
            print('%s:%d:%d  [%s/%s]  %s' % (
                f['file'], f['line'], f['column'], f['category'], f['strength'], f['match']))
            print('    context: %s' % f['context'])
    verdict = 'clean'
    if findings and (args.fail_on == 'any' or strong):
        verdict = 'leaks_found'
    elif findings:
        verdict = 'leaks_found_strong_only'
    print('RESULT=%s' % verdict)
    return 0 if verdict in ('clean', 'leaks_found_strong_only') else 1


if __name__ == '__main__':
    sys.exit(main())
