# Signature analysis — necessity, source, freshness, binding

**What this answers:** whether a parameter must be computed, what it is made of, which values are
safe to compare, and when the evidence is enough to stop. **When to load this:** a request carries
`sign`, `token`, `m`, `nonce`, a dynamic cookie, or a custom header.

## First question: is it checked at all?

Do not reverse before testing necessity. Take a successful request and remove or replace the
parameter, one change at a time:

| Change | Result | Meaning |
|---|---|---|
| remove the field | still S3 | R0; do not compute it |
| replace with empty/zero | still S3 | likely unused on this endpoint |
| replay an old value | rejected | freshness or one-time check |
| replay a value from another request | rejected | content/session binding |
| change one character | rejected | value is checked, but not necessarily fully |

Record the endpoint, date, and session state. A conclusion for one endpoint does not transfer to
another endpoint, another client, or another day.

## Find the I/O boundary

You need two things, not the whole algorithm:

- the **plaintext input** the page passes to the value-producing function;
- the **output** that goes on the wire.

Ways to get them, in increasing interference:

1. call the located entry point in the page and read its return;
2. let the SDK build the headers, but stop before the native send (collect the value without sending);
3. let the native send fail so the SDK still completes its signing path;
4. abort at the network layer (the SDK may believe it sent, which can update internal state).

Verify the value was not already sent: check the network record, not the console log.

## Three sources of a value

| Source | Meaning | Use |
|---|---|---|
| page-sent | already left the browser | structure sample only; may be one-time |
| page-generated, unsent | generated but never left | control, ceiling proof, R5 |
| local-generated | algorithm or runtime | candidate |

Never compare a local value against a page-sent value and call that a match. "Same as the page" is
ambiguous until you say which page value and whether it was used.

## Reverse tracing from the output

When the algorithm is obscured, start from the known final value and walk backwards through logs:

1. search the log for the first 8–12 characters of the output;
2. find the call whose return equals the output;
3. read its arguments — that is the input to the final step;
4. repeat until you reach a string built from user input, time, a constant, or storage;
5. classify each leaf: fixed, timestamp, random, session, content.

This reaches the formula without reading the interpreter. It requires a log that records arguments and
returns, and a way to find the target call among many. Filter by time window, string length, and value
fragment.

## Multi-request comparison

Capture two or three requests with controlled differences:

| Change | What a changed output proves |
|---|---|
| same input, later time | time participates |
| one query parameter changed | that parameter participates |
| same input, different session | session binding |
| same input, different endpoint | endpoint binding |
| same input, same time, different result | random/nonce, or server-side state |

Do not infer participation from a single pair. A parameter may be included but masked, hashed with a
constant, or ignored. The controlled change is the evidence.

## Opaque tokens

When the value is an envelope (base64 of a binary blob, a JWT-like string, a fixed prefix plus a
random suffix), do not try to reproduce every byte first. Analyze:

- outer encoding and checksum;
- fixed and variable sections;
- per-byte variability across samples;
- internal length fields and magic values;
- whether the variable part is encrypted, signed, or just random.

`python scripts/token_inspect.py samples.txt --encoding base64 --xor-align` reports the envelope,
entropy, and position variability. If the variable part is a random nonce plus a signature, reproduce
the signature and generate a fresh nonce; do not replay the sample.

## Freshness and binding experiments

| Pairing | Question |
|---|---|
| clean-environment value + target session | bound to login/device? |
| value from account A + account B session | bound to account? |
| value from endpoint X + endpoint Y | bound to endpoint? |
| same value, different body | bound to request content? |
| same value, second send | reusable? |
| value generated N seconds ago | how long is it valid? |

Run these only after the control succeeds, and keep the batch small. A successful pairing means
"not bound in this case, today", not a permanent rule.

## When you have enough

You have enough when an **unused** page-generated value plus a local HTTP client reaches S3, and the
local value also reaches S3 with a fresh input. At that point the value, the session, and the
transport have each been shown to work separately. Further reverse engineering is a cost decision, not
a correctness requirement.

Close with the five-line format in `references/problem-routing.md`.
