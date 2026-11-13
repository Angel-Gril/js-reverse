#!/usr/bin/env python3
"""Turn a stated intent into a route, or say why the intent is not well-posed.

This is deterministic: an intent maps to capabilities, references, and first
steps. It does not inspect a target. It exists so the first question is asked
before an hour is spent on the wrong layer.

Usage:
    python scripts/plan.py --list
    python scripts/plan.py sign-parameter
    python scripts/plan.py unlock-value --from-file bundle.js
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

try:
    import capabilities as cap
except Exception:  # pragma: no cover
    cap = None  # type: ignore[assignment]

INTENTS = {
    'sign-parameter': {
        'title': 'Produce a request parameter the server accepts',
        'questions': [
            'Is the field checked at all? Remove/replace it before reversing.',
            'Where is the value written, and is it produced in a worker/iframe?',
            'Is it fresh, one-time, or bound to the session or body?',
        ],
        'capabilities': ['python', 'node'],
        'references': ['references/signature-analysis.md', 'references/crypto-and-encoding.md',
                       'references/controlled-experiments.md'],
        'steps': [
            'capture one control request and the business response',
            'remove the field in groups and re-test; stop at R0 if S3 holds',
            'locate the setter and the producing call stack',
            'capture an unused value and the exact input string',
            'reproduce, then test a fresh input online',
        ],
        'limits': 'A correct value can still be rejected by session, transport, or server policy.',
    },
    'decrypt-response': {
        'title': 'Decode or decrypt a response body',
        'questions': [
            'Is the page decoding it in JS, or is it a normal HTTP encoding?',
            'Does the key come from the response, a fixed constant, or the session?',
            'Is the plaintext validated by a checksum or a business code?',
        ],
        'capabilities': ['python'],
        'references': ['references/crypto-and-encoding.md', 'references/hooking.md'],
        'steps': [
            'capture the raw body and the parsed object',
            'hook the decoder input/output once',
            'identify encoding, cipher, key, IV, mode, padding',
            'reproduce on a second response',
        ],
        'limits': 'A session-delivered key makes key derivation part of the algorithm.',
    },
    'unlock-value': {
        'title': 'Make a locally generated value accepted',
        'questions': [
            'Which layer fails: value, session, request shape, transport, or policy?',
            'Is the control valid right now?',
            'Does the local runtime read the same environment as the page?',
        ],
        'capabilities': ['python', 'node', 'browser'],
        'references': ['references/problem-routing.md', 'references/environment-emulation.md',
                       'references/controlled-experiments.md'],
        'steps': [
            'restore a page-path control',
            'run the standard three groups',
            'record a read-difference before patching',
            'move up the route ladder if patches do not converge',
        ],
        'limits': 'If the server owns the decision, no local value will work.',
    },
    'deobfuscate': {
        'title': 'Make obfuscated JavaScript readable',
        'questions': [
            'Is this minification, obfuscation, a VM, or WASM?',
            'Do you need to read the algorithm, or only call it?',
            'Does the server ship different code per session?',
        ],
        'capabilities': ['python', 'node'],
        'references': ['references/obfuscation-and-ast.md', 'references/jsvmp.md',
                       'references/bundles-and-webpack.md'],
        'steps': [
            'triage the file and identify the family',
            'extract the decoder/string table before rewriting',
            'run one rewrite pass and re-parse',
            'verify behaviour, not readability',
        ],
        'limits': 'A VM needs observation/execution, not AST rewriting.',
    },
    'recover-jsc': {
        'title': 'Recover JavaScript from a .jsc / V8 cached-data blob',
        'questions': [
            'Is the file raw cached data, base64 text, or brotli-wrapped?',
            'Which exact V8 tuple and embedder build produced it?',
            'Do you need readable source, or only a callable reproduction?',
        ],
        'capabilities': ['python', 'node', 'd8'],
        'references': ['references/jsc-and-v8-bytecode.md', 'references/obfuscation-and-ast.md',
                       'references/version-tracking.md'],
        'steps': [
            'hash the blob and parse the header; confirm payload bounds',
            'recover the version tuple from the version hash',
            'obtain a d8 built for that exact tag and embedder flags',
            'disassemble, then decompile without reformatting the listing',
            'exercise one recovered function on a known input before trusting the algorithm',
        ],
        'limits': 'Decompilation is approximate; a version-hash match does not prove the build flags match.',
    },
    'automate-collection': {
        'title': 'Deliver a program that collects the target data',
        'questions': [
            'What exactly must the program return, and over how many requests?',
            'Which auth/session source and renewal path?',
            'Is the value computable without a browser?',
        ],
        'capabilities': ['python', 'node'],
        'references': ['references/delivery.md', 'references/version-tracking.md',
                       'references/controlled-experiments.md'],
        'steps': [
            'state the deliverable as a testable sentence',
            'choose the lowest route that reaches S3',
            'implement from a template with send-time dynamic fields',
            'validate fresh inputs and the failure path',
            'record hash, scope, and limitations',
        ],
        'limits': 'A browser-assisted route is not browser-free.',
    },
    'triage': {
        'title': 'Tell me what this JS/bundle is and what to try next',
        'questions': [
            'Which request carries the value?',
            'Which script owns it, and what is its hash?',
            'Is the code plain, obfuscated, VMP, or WASM?',
        ],
        'capabilities': ['python'],
        'references': ['references/recon.md', 'references/obfuscation-and-ast.md'],
        'steps': [
            'capture the request and the control response',
            'inventory scripts and hashes',
            'run js_triage and resolve the top signals',
            'choose a route from the result',
        ],
        'limits': 'Triage is a map, not a verdict.',
    },
}


def _from_file(path):
    name = os.path.basename(path).lower()
    if name.endswith(('.jsc', '.jsc.b64', '.jsc.bin')):
        return 'recover-jsc'
    if name.endswith('.wasm'):
        return 'unlock-value'
    if name.endswith(('.js', '.mjs', '.cjs')):
        return 'triage'
    return 'triage'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('intent', nargs='?', help='intent name (see --list)')
    ap.add_argument('--list', action='store_true', help='list intents')
    ap.add_argument('--from-file', metavar='PATH', help='choose an intent from a file')
    ap.add_argument('--json', action='store_true', help='machine-readable output')
    args = ap.parse_args(argv)

    if args.list:
        for name, item in sorted(INTENTS.items()):
            print('%-22s %s' % (name, item['title']))
        return 0

    intent = args.intent or (_from_file(args.from_file) if args.from_file else None)
    if not intent or intent not in INTENTS:
        ap.print_help()
        return 2

    item = INTENTS[intent]
    rows = cap.resolve(item['capabilities']) if cap else []
    report = dict(item, intent=intent, capabilities_resolved=rows)
    if args.json:
        print(json.dumps(report, indent=2))
        return 0

    print('# %s' % item['title'])
    if args.from_file:
        print('source: %s' % os.path.abspath(args.from_file))
    print('\nQuestions that decide whether this is well-posed:')
    for q in item['questions']:
        print('  - %s' % q)
    print('\nCapabilities:')
    for row in rows:
        print('  %-14s %-10s %s' % (row['name'], row['status'], row['detail']))
    print('\nFirst steps:')
    for i, step in enumerate(item['steps'], 1):
        print('  %d. %s' % (i, step))
    print('\nReferences:')
    for ref in item['references']:
        print('  - %s' % ref)
    print('\nLimit: %s' % item['limits'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
