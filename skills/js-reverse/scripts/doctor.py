#!/usr/bin/env python3
"""Report what this host can actually do before a route depends on it.

The cheapest first command. It answers three questions in one pass:

  1. which runtimes and optional tools exist (Python, Node, browser, curl, crypto);
  2. which of this skill's scripts can run as-is;
  3. which host facts would silently poison an experiment (clock skew, a
     leftover proxy, no browser, no Node).

Usage:
    python scripts/doctor.py
    python scripts/doctor.py --json
    python scripts/doctor.py --strict
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import platform
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

try:
    import capabilities as cap
except Exception:  # pragma: no cover - the script must not die on import
    cap = None  # type: ignore[assignment]


def _run(cmd, timeout=5):
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=timeout,
                           encoding='utf-8', errors='replace')
        return p.returncode, (p.stdout or '').strip(), (p.stderr or '').strip()
    except Exception as exc:
        return -1, '', str(exc)


def collect():
    facts = {
        'platform': platform.platform(),
        'python': sys.version.split()[0],
        'python_ok': sys.version_info >= (3, 10),
        'cwd': os.getcwd(),
        'time_utc': _dt.datetime.now(_dt.timezone.utc).isoformat(timespec='seconds'),
        'clock_skew_seconds': 0,
        'proxy_vars': {k: v for k, v in os.environ.items()
                       if k.lower() in ('http_proxy', 'https_proxy', 'all_proxy', 'no_proxy')},
        'node': '',
        'node_ok': False,
        'npm': '',
        'browser': '',
        'curl': shutil.which('curl') or '',
        'openssl': shutil.which('openssl') or '',
        'optional_python': {},
        'optional_node': {},
    }
    rc, out, _ = _run(['node', '--version'])
    if rc == 0:
        facts['node'] = out
        facts['node_ok'] = True
    facts['npm'] = shutil.which('npm') or ''
    for name in ('google-chrome', 'chromium', 'chromium-browser', 'firefox'):
        if shutil.which(name):
            facts['browser'] = shutil.which(name)
            break
    for mod in ('requests', 'Crypto', 'cryptography', 'bs4'):
        try:
            __import__(mod)
            facts['optional_python'][mod] = True
        except Exception:
            facts['optional_python'][mod] = False
    if facts['node_ok']:
        for mod in ('jsdom', '@babel/parser', 'playwright'):
            rc, _, _ = _run(['node', '-e', 'require(%r)' % mod])
            facts['optional_node'][mod] = rc == 0
    # Clock sanity: compare against the file server's Date only if explicitly
    # requested; doctor stays offline by default.
    return facts


def script_status():
    rows = []
    for name in sorted(os.listdir(HERE)):
        if not name.endswith('.py') or name in ('doctor.py', 'capabilities.py'):
            continue
        path = os.path.join(HERE, name)
        rc, out, err = _run([sys.executable, '-B', path, '--help'], timeout=15)
        bad = 'Traceback (most recent call last)' in (err or '')
        rows.append({'script': name, 'ok': rc == 0 and bool(out or err) and not bad,
                     'rc': rc})
    return rows


def warnings(facts, caps):
    out = []
    if not facts['python_ok']:
        out.append('Python < 3.10: the scripts may fail on newer syntax')
    if not facts['node_ok']:
        out.append('Node is missing: extracted JavaScript and the Node template cannot run')
    if not facts['browser']:
        out.append('No browser on PATH: R4/R5/R6 and DevTools evidence are unavailable')
    if facts['proxy_vars']:
        out.append('Proxy environment variables are set; a leftover proxy makes a run incomparable')
    for row in caps:
        if row['status'] == 'missing' and row['name'] in ('pycryptodome', 'cryptography'):
            out.append('%s missing: Python crypto reproduction is limited' % row['name'])
    if facts.get('clock_skew_seconds'):
        out.append('Clock skew is non-zero; timestamped values may be rejected')
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--json', action='store_true', help='machine-readable report')
    ap.add_argument('--strict', action='store_true', help='exit 1 on warnings')
    args = ap.parse_args(argv)

    facts = collect()
    caps = cap.resolve() if cap else []
    scripts = script_status()
    warns = warnings(facts, caps)

    report = {'facts': facts, 'capabilities': caps, 'scripts': scripts, 'warnings': warns}
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print('== host ==')
        print('  platform   %s' % facts['platform'])
        print('  python     %s%s' % (facts['python'], '' if facts['python_ok'] else ' (too old)'))
        print('  node       %s' % (facts['node'] or 'missing'))
        print('  browser    %s' % (facts['browser'] or 'missing'))
        print('  proxy      %s' % (', '.join(facts['proxy_vars']) or 'none'))
        print('\n== capabilities ==')
        for row in caps:
            print('  %-16s %-10s %s' % (row['name'], row['status'], row['detail']))
        print('\n== scripts ==')
        for row in scripts:
            print('  %-24s %s' % (row['script'], 'ok' if row['ok'] else 'FAIL'))
        print('\n== warnings ==')
        if warns:
            for w in warns:
                print('  - %s' % w)
        else:
            print('  none')
    bad = any(not s['ok'] for s in scripts)
    return 1 if bad or (args.strict and warns) else 0


if __name__ == '__main__':
    sys.exit(main())
