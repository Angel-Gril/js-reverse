# Evidence summary

**What this answers:** what this skill has actually exercised, how strong each claim is, and where the
evidence lives. **When to load this:** before citing a capability, or when deciding whether a route is
measured or merely documented.

## Scope of this record

This repository was assembled from reference material and tested offline. It has **no end-to-end
measurement against a live target**. That is a deliberate limit, not a hidden one: the scripts are
tested with synthetic fixtures, and the methodology is documented from public sources. Any statement
about a real site is `unverified` here.

## Capability rows

| Capability | Conclusion | Strength | Evidence |
|---|---|---|---|
| script triage | reports size, hash, library fingerprints, endpoints, obfuscation/VMP signals | observed (offline fixture) | `scripts/js_triage.py`, `tests/unit/test_js_triage.py` |
| value classification | distinguishes hex/base64 length families and standard-hash candidates | observed (offline fixture) | `scripts/crypto_id.py`, `tests/unit/test_crypto_id.py` |
| request diff | field-level diff with redaction, allow/must-change checks | observed (offline fixture) | `scripts/request_audit.py`, `tests/unit/test_request_audit.py` |
| token inspection | envelope, entropy, position variability | observed (offline fixture) | `scripts/token_inspect.py`, `tests/unit/test_token_inspect.py` |
| environment diff | missing/extra/value differences and ranked keys | observed (offline fixture) | `scripts/envdiff.py`, `tests/unit/test_envdiff.py` |
| baseline | create/check manifest with hashes and identity | observed (offline fixture) | `scripts/baseline.py`, `tests/unit/test_baseline.py` |
| bounded folding | summary plus complete record, caps admitted | observed (offline fixture) | `scripts/fold.py`, `tests/unit/test_fold.py` |
| hook generation | emits runnable hooks for the documented surfaces | observed (syntax check) | `scripts/hookgen.py` |
| deobfuscation scan | classifies signals and extracts candidate tables; does not rewrite | observed (offline fixture) | `scripts/deob_scan.py`, `tests/unit/test_deob_scan.py` |
| JSC header | parses both cached-data header layouts and recovers the version tuple by bounded brute force | observed (Node fixture; classic layout synthetic) | `scripts/jsc_header.py`, `tests/unit/test_jsc_header.py` |
| host probe | reports Python/Node/browser tool availability | observed (this host) | `scripts/doctor.py` |
| reference methodology | routes, gates, experiments, and failure catalogue | inferred from public material | `references/routing.md` plus the reference files |
| JSC disassembly/decompilation | documented d8 + View8 route; no listing was produced here | unverified | `references/jsc-and-v8-bytecode.md` |
| live-target success | none performed | unknown | no record |

## What the offline tests prove

- the script parses, runs, and emits the documented fields;
- the output shape is stable for a fixed fixture;
- the documented command line exists;
- the repository's structural gates pass.

They do **not** prove:

- a route works on a real site;
- a server accepts a reproduced value;
- a fingerprint patch is sufficient;
- a deobfuscation pass preserves semantics on an unknown sample.

## How to strengthen this record

For each route, record on a target you are authorized to test:

1. the SDK URL and SHA-256;
2. the exact command and input;
3. the observed output and the business response;
4. the control and the single variable;
5. the level reached and the date.

Until those exist, the row stays `inferred` or `unknown`, and the deliverable says so.
