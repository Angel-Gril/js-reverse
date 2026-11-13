# Controlled experiments — attribution on a black box

**What this answers:** how to spend few online requests to distinguish value, session, request shape,
transport, and server policy. **When to load this:** a value is rejected, a batch flips, or you are
about to call a cause without a control.

## Write the experiment sheet first

| Field | Content |
|---|---|
| Question | the one thing this batch answers |
| Expected split | result X means A; result Y means B |
| Fixed | fields and sources held constant |
| Variable | the single thing changed |
| Unfixed | things you know you cannot control |
| Budget | maximum requests in the batch |
| Stop | results that end the batch immediately |

If you cannot write "result X means A", the experiment is not ready to send.

## Pre-send gates

Any failure means do not send, record `not_sent`:

1. the page's current SDK matches the local copy (URL/hash);
2. the session/token has enough remaining lifetime for the batch;
3. the value being tested has not already been sent;
4. capture, template, and cookies come from the same page and moment;
5. the batch is within budget and has no unresolved rejection;
6. if both sides can export an internal product, compare it offline before sending.

## The standard three groups

| Group | Non-dynamic fields | Dynamic value | Question |
|---|---|---|---|
| A | real request | new real value | is the baseline valid now? |
| A2 | frozen A template | a new real value | is the frozen template itself the problem? |
| B | the same frozen template | local value | can the local value replace the real one? |

Run A, then A2, then B. If a group fails, do not run the next. `not_sent` is not a failure. Keep all
three in one batch; cookies and tokens change across batches.

Interpretation:

| A | A2 | B | Meaning | Next |
|---|---|---|---|---|
| pass | pass | fail | local value is the problem | Chain E |
| pass | fail | not run | frozen field is time/binding-sensitive | isolate freshness/binding |
| fail | not run | not run | control invalid | restore baseline |
| pass | pass | pass | earlier failure was session/freshness | check the gate log |

## Read back the single variable

"Only X changed" must be checked on the actual sent request, not on the script's intent. Common leaks:

- a timestamp/random field regenerated in one group;
- a negative control reusing an earlier one-time value;
- the HTTP client adding or reordering headers;
- a helper retrying silently, so the attempt count is unknown.

`python scripts/request_audit.py base.json candidate.json --allow x-sign --must-change x-sign`
reports field-level differences with values redacted. If an unexpected field differs, the experiment is
not single-variable.

## When one variable does not flip

Two parallel gates can produce the same rejection. Use the cross matrix instead of a one-way test:

| | real value | local value |
|---|---|---|
| page channel | control | reverse control |
| local client | forward control | candidate |

| forward | reverse | Meaning |
|---|---|---|
| pass | fail | value is the problem |
| fail | pass | transport/channel is the problem |
| fail | fail | control valid: both gates closed |
| pass | pass | neither alone is the cause; check the combination |

Use the production client for the local arm. Two clients that both happen to pass a gate cannot
distinguish it.

## Stability batches

When the same construction flips across runs, one result is not evidence.

- Declare the number of runs and the budget in advance.
- Report successes and flips, not a single point.
- Re-run all fixed samples, not only the last failure.
- Stop immediately on a rate/account signal.
- Do not use a stability batch to bypass a rejection that has a clear cause.

## Measurement control

"No difference" may mean the instrument cannot see the difference.

- **A/A**: measure the same configuration twice; list fields that naturally vary and exclude them.
- **Positive control**: change a known-sensitive setting and confirm the instrument sees it.
- **Fold randomness**: remove nonces/public-key bytes before comparing.

This applies to hooks, traces, readbacks, and transport captures.

## Result classes

| Class | Meaning | Must not be written as |
|---|---|---|
| `not_sent` | gate blocked the request | failure |
| `transport_error` | timeout/connection error; arrival unknown | rejected |
| `rejected` | explicit refusal, including business error in HTTP 200 | signature wrong |
| `accepted` | not refused, target assertion missing/failed | success |
| `target_ok` | S3 reached | stable |

## Strength words

| Word | Condition |
|---|---|
| observed | recorded, no control |
| supported | control direction agrees, some variables unfixed |
| excluded | changing this alone does not flip the result (not "unnecessary" under parallel gates) |
| proven | valid control, single-variable readback, repeatable |
| unverified | never run |

## Budget and stop

- One batch answers one question.
- Stop on rejection, preserve the request and response.
- Before the next request, state what differs from the last and what you expect.
- No acceleration, concurrency, or retry-luck.
- Keep failed and unsent batches; do not overwrite the last success.
