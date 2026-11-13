# js-reverse

An Agent Skill for **JavaScript reverse engineering on Web APIs**: finding where a signature, token,
cookie, or ciphertext comes from; reproducing it; proving the server accepts it; and keeping the result
usable after the next SDK release.

It is a skill, not a tutorial: a short decision-oriented `skills/js-reverse/SKILL.md`, references
loaded only when a step needs them, and parameterised scripts that run on a bare Python 3.10+.

Proudly supported by the [LINUX DO](https://linux.do) community.

## How an agent is expected to use it

`skills/js-reverse/SKILL.md` is a procedure with gates, not background reading. The observed failure
mode is not ignorance — a model reads the whole page, agrees with it, and then reasons from first
principles anyway. Five things are meant to be acted on:

- **Five operating rules (O1–O5).** Where they conflict with the plan, they win until evidence does.
- **A symptom index.** A matching row is a stop signal: load that file before the next command.
- **Five gates (G1–G5).** Each is an action with a pass criterion; "I understand the idea" clears none.
- **A two-strike rule and stop conditions.** Two failures of the same shape mean the diagnosis is
  wrong, not the parameters.
- **A definition of done (six items).** A clean log is not one of them.

The first command is `python skills/js-reverse/scripts/doctor.py`: it reports which routes this host
supports and which host facts would silently poison an experiment. `plan.py` turns an intent into the
capabilities, first steps, and references it needs.

## What it is good at

- Deciding **fast** whether a request is achievable by changing the client at all, instead of spending
  hours on a decision the server owns.
- Separating a **valid-looking value** from an **accepted value** by the target's business response,
  not by HTTP 200.
- Finding a value at runtime with **breakpoints, call stacks, scope, and hooks** instead of reading a
  minified bundle line by line.
- Reproducing standard and custom **crypto/encoding** patterns, and knowing when to stop approximating
  and extract the original function.
- Making **obfuscation and JSVMP** work tractable through triage, I/O boundaries, and observation
  rather than a promise of full decompilation.
- Recovering JavaScript from **Electron/Node `.jsc` or V8 cached bytecode**: header parsing, version
  recovery, a matching d8 disassembly, and an honest boundary on decompiled output.
- Running an extracted SDK in **vm/jsdom**, and knowing when the environment is the algorithm and a
  real runtime is the honest route.
- Keeping a conclusion honest with **controlled experiments, source isolation, and version hashes**.

## Structure

`SKILL.md`, references, scripts, templates, and evidence live inside `skills/js-reverse/`. Everything
at the repository root is maintenance tooling.

```
skills/js-reverse/SKILL.md          procedure with gates: five moves -> O1-O5 -> symptom index
                                    -> G1-G5 -> thirteen questions -> routes -> workflow
                                    -> done -> stops -> constraints
skills/js-reverse/references/       loaded on demand, one topic each; the inventory is
                                    skills/js-reverse/references/routing.md
skills/js-reverse/scripts/          parameterised, path-agnostic, standard-library Python
skills/js-reverse/templates/        runnable Node/Python clients, a vm sandbox, browser hooks
skills/js-reverse/evals/            with-skill/without-skill cases (skeleton, not executed)
skills/js-reverse/evidence/         capability matrix and known limitations
tests/                              executable regression suite
docs/tool-verification/            measurement records (not shipped)
```

The reference library is indexed, not memorised: `skills/js-reverse/references/routing.md` carries
every reference with when to load it and every script with what it does.

## Install

This is a skills repository: the skill lives at `skills/js-reverse/`, the layout the `skills` CLI
resolves, and it is installed by name.

```
npx skills add <owner>/js-reverse --list
npx skills add <owner>/js-reverse --skill js-reverse -y
npx skills use  <owner>/js-reverse`js-reverse
```

Once installed, the agent loads `skills/js-reverse/SKILL.md` when a task matches its description and
pulls in a reference only when a step needs it.

## Quick start

```
python skills/js-reverse/scripts/doctor.py
python skills/js-reverse/scripts/plan.py sign-parameter
python skills/js-reverse/scripts/js_triage.py page-scripts/ --out runs/triage/
python skills/js-reverse/scripts/crypto_id.py --plain 123456 <value>
python skills/js-reverse/scripts/hookgen.py --type xhr --target /api/login --out runs/hooks.js
```

Templates:

```
cp -r skills/js-reverse/templates/node-request/ my-client/
cp -r skills/js-reverse/templates/python-request/ my-client/
```

## Tooling

Nothing is mandatory. The Python scripts use the standard library; Node is needed only to run extracted
JavaScript, and a browser only for R4–R6 routes. `doctor.py` reports the actual host, and
`capabilities.py` is the registry behind it. If the toolchain is not on `PATH`, pass explicit paths or
use the templates as a starting point.

| Script | What it keeps honest |
|---|---|
| `skills/js-reverse/scripts/doctor.py` | what this host can really do, before a route depends on it |
| `skills/js-reverse/scripts/plan.py` | an intent's capabilities, first steps, and limits |
| `skills/js-reverse/scripts/js_triage.py` | bundle size, hash, libraries, endpoints, obfuscation/VMP signals, `.jsc` container detection |
| `skills/js-reverse/scripts/crypto_id.py` | value shape and standard-hash candidates |
| `skills/js-reverse/scripts/deob_scan.py` | obfuscation family and candidate string tables, without claiming a rewrite |
| `skills/js-reverse/scripts/hookgen.py` | runnable observation hooks for the common native surfaces |
| `skills/js-reverse/scripts/envdiff.py` | browser/local environment differences, ranked by known read sites |
| `skills/js-reverse/scripts/request_audit.py` | whether an experiment really changed one variable |
| `skills/js-reverse/scripts/token_inspect.py` | envelope, entropy, and position variability |
| `skills/js-reverse/scripts/baseline.py` | SDK and fixture identity by SHA-256 |
| `skills/js-reverse/scripts/fold.py` | a bounded summary of a large record, with caps admitted |
| `skills/js-reverse/scripts/jsvmp_loader_decode.py` | base64/varint/ZigZag decode of a jsvmp program literal |
| `skills/js-reverse/scripts/jsc_header.py` | V8 cached-data header layout, payload bounds, and version-hash recovery |
| `skills/js-reverse/scripts/scan_leaks.py` | target identity and credentials on the tracked surface before publishing |

## Scope

Built for your own software, samples you are authorized to analyze, and competition sandboxes;
published for learning, research, and authorized security testing only. It ships no target data, no
credentials, and no exploit payloads.

It does not defeat a server-side authority, does not promise a general JSVMP decompiler, does not
bypass human-verification controls outside an authorization, and does not guarantee a result across
browser versions, sites, or dates. The detailed boundary is
`skills/js-reverse/references/coverage-and-limits.md`.

Before building, read `skills/js-reverse/references/pitfalls.md`. Every entry is a failure that
produced a working-looking artifact.

## Repository maintenance

Six tools at the root are not part of the installed skill. Each carries its own docstring;
`CONTRIBUTING.md` states what a green run means.

| Tool | What it keeps honest |
|---|---|
| `check_repo.py` | layout, frontmatter, script `--help`, referenced paths, README paths, no target identity |
| `check_refs.py` | a cross-reference that names a section reaches a real heading |
| `check_routing.py` | the on-demand inventory still matches the entry point, row for row |
| `check_commands.py` | every documented command exists in the script's argparse table |
| `check_budget.py` | the always-loaded part does not creep |
| `build_scripts.py` | machine-specific leftovers: absolute paths, credentials |

The other half of a green run is `python -m pytest -q` plus lint. CI runs the gates, the suite on
Python 3.11–3.14, and `mypy`/`flake8`.

## Disclaimer

The material is provided as is, without warranty. Results are recorded as measured; nothing promises
that a route works on your target, host, or toolchain. Verify before trusting, work on copies, and stay
inside the authorization boundary.
