# Contributing

This repository is a skill plus the evidence behind it. Two properties keep it maintainable, and both
are enforced by scripts rather than requested in prose:

- **every claim carries a strength label**, and
- **every structural relationship is checked** — paths resolve, the inventory matches the entry point,
  documented commands exist, and the always-loaded part has not crept.

A green run proves consistency, not correctness. Only the labels and the evidence record answer whether
a mechanism works on a real target.

## Run the gates before pushing

```
python check_repo.py
python check_refs.py
python check_routing.py
python check_commands.py
python check_budget.py
python -m pytest -q
```

The gates need no browser, sample, or network. CI runs the same set on Python 3.11–3.14 plus `mypy`
and `flake8`.

## What each gate owns

| Gate | Owns | Cannot see |
|---|---|---|
| `check_repo.py` | frontmatter, script `--help`, reference paths, reachability, README paths | whether a claim is true |
| `check_refs.py` | section and pitfall references reach a real heading | whether the section still says what the link implies |
| `check_routing.py` | symptom mirror and inventory match the directory | semantics — a file can be named in the wrong row |
| `check_commands.py` | documented `python scripts/x.py --flag` matches argparse | commands inside unattributed fences |
| `check_budget.py` | `SKILL.md` size, index-row length, navigable long files | whether a new file is load-bearing |

## Keeping changes in step

| If you add or change | Also do | Caught by |
|---|---|---|
| a reference file | name it in `skills/js-reverse/references/routing.md`; make it reachable from SKILL.md or README; add a "when to load" head if it passes 100 lines | `check_routing.py`, `check_repo.py`, `check_budget.py` |
| a script | add a row to the script table; declare it in `capabilities.py` if it is a capability | `check_routing.py`, `check_repo.py` |
| a symptom row | mirror it in `routing.md` | `check_routing.py` |
| a heading | update section references | `check_refs.py` |
| a documented command | copy the real flags from `--help` | `check_commands.py` |
| `SKILL.md` | watch the budget; the whole file loads on activation | `check_budget.py` |
| a capability claim | update `skills/js-reverse/evidence/capability-matrix.json` and the summary | review |
| a pitfall | next number, same four headings (Symptom / Root cause / Why hard to see / The rule) | review |

## Label discipline

Every claim is `observed`, `inferred`, `unverified`, or `unknown`.

- `observed` requires a command and its output.
- `inferred` follows from a mechanism or a neighbouring measurement.
- `unverified` is assumed or reported elsewhere.
- `unknown` is missing coverage, never a negative result.

A measurement on one SDK build, one account, or one day states that scope. A number without its scope is
how a correct measurement becomes a wrong claim.

## Pull requests

- Say what you ran, with the command and the output that matters.
- Label your own claims.
- Keep a narrow change with a stated boundary over a broad one with an implied guarantee.
- Do not treat a green CI run as approval; it proves paths and code run, not that the claim is true.

## Changing the gates

A gate can be blind (a defect passes) or noisy (a clean tree fails). Both are testable. When you fix a
gate, add the test that would have caught the defect, and say which defect it was written against.
