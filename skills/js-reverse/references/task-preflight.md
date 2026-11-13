# Task preflight — the first five minutes

**What this answers:** what to check once at the start of a task, what to reuse, and when a change
invalidates earlier evidence. **When to load this:** first entry into a task, or after a browser,
session, SDK, or account change.

## First task

1. Read the user's workspace, existing code, and prior notes before creating anything new.
2. Restate the deliverable as a testable sentence.
3. Confirm authorization and the request budget.
4. Capture one control request and response.
5. Record the SDK URLs and hashes.
6. Run `python scripts/doctor.py`.
7. Classify with the thirteen questions before choosing a route.
8. Write the first checkpoint in the live record.

Do this once; on later tasks in the same workspace, reuse the record and re-check only what changed.

## Reuse before rebuilding

Check for:

- an existing client or signing function;
- a baseline manifest and version record;
- captured samples and fixtures;
- a previous conclusion with its scope;
- a known limitation.

A new implementation that ignores an existing one is a common way to lose a working baseline.

## Re-check triggers

| Change | What to re-check |
|---|---|
| browser restart or disconnect | environment, current page, session |
| navigation or frame change | page context, hook placement |
| SDK URL/hash change | code location, version record |
| account or login change | session binding, fresh control |
| new day | token freshness, rate state, server policy |
| hook/emulation change | original vs observed value |

Do not reset everything on every change; re-check the affected items only.

## Preflight output

    Authorized: yes/no, scope
    Control: request + response identity
    SDK: URL + hash
    Deliverable: sentence and form
    Route: R? (first choice)
    Budget: N requests
    Stop: conditions
    Open: first question

If any line is unknown, that is the first task, not a detail to defer.
