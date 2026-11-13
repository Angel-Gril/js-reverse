# Benchmark

No live-target benchmark has been run for this repository. The scripts are exercised against synthetic
fixtures in `tests/unit/`; the methodology is documented from public material.

| Dimension | Target | Scripts exercised | Result | Strength |
|---|---|---|---|---|
| script triage | synthetic JS fixture | `skills/js-reverse/scripts/js_triage.py` | documented fields emitted | observed (offline) |
| value classification | MD5/base64 fixtures | `skills/js-reverse/scripts/crypto_id.py` | standard candidate matched | observed (offline) |
| request diff | two synthetic captures | `skills/js-reverse/scripts/request_audit.py` | single-variable detected | observed (offline) |
| environment diff | two synthetic snapshots | `skills/js-reverse/scripts/envdiff.py` | missing/changed reported | observed (offline) |
| baseline | synthetic SDK file | `skills/js-reverse/scripts/baseline.py` | hash change detected | observed (offline) |
| JSC header | Node-generated cachedData, V8 13.6.233.17 | `skills/js-reverse/scripts/jsc_header.py` | header/bounds parsed and version tuple recovered | observed (offline) |
| live target | none | none | not run | unknown |

A future pass must add the target, the command, the control, and the business assertion before any row
can move above `unknown` for live behaviour.
