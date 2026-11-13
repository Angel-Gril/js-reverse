# Pitfalls — failures that produced a working-looking artifact

**What this answers:** the recurring ways a JS reverse result looks correct and is not. **When to load
this:** before building, and whenever a result is puzzling. Each entry has the same four headings.

## P1 — The local value has the right shape

**Symptom.** A 32-hex value is generated, the request returns HTTP 200, and the data is empty or a
business error.

**Root cause.** Shape checks are S1. The algorithm may be wrong, the input string may differ, or the
value may be bound to a session.

**Why it is hard to see.** The generator "works", and status code 200 looks like success.

**The rule.** Assert the business response, not the shape and not the status. A value is unverified
until the target accepts it and returns the requested data.

## P2 — A used value is compared with a local value

**Symptom.** The local value differs from the browser's by a few characters; every adjustment fails.

**Root cause.** The browser value was already sent and may be one-time; the local value is a candidate,
not a replay.

**Why it is hard to see.** Both look like the same parameter and the formats match.

**The rule.** Compare only an unused page-generated value with the local value, or compare the input to
the producing function, not the transmitted output.

## P3 — One variable changed, but not the one claimed

**Symptom.** The experiment says "only the signature changed", yet the result flips unpredictably.

**Root cause.** A timestamp, nonce, or header order changed in one arm; the client added a header; a
helper retried.

**Why it is hard to see.** The script's intent is single-variable; the actual request is not.

**The rule.** Read back the sent request and diff every field. If an unclaimed field differs, the
experiment is not single-variable.

## P4 — The control failed, and the candidate was blamed

**Symptom.** The local value is rejected; the report says the algorithm is wrong.

**Root cause.** The real path was already broken (expired session, rate limit, changed SDK).

**Why it is hard to see.** The local failure is the loudest event.

**The rule.** Restore a real success before evaluating a candidate. A batch with an invalid control has
no attribution value.

## P5 — The SDK is stale

**Symptom.** A previously working reproduction now fails; the code looks unchanged.

**Root cause.** The page loads a new script version, or a new chunk holds the signing code.

**Why it is hard to see.** The local file still "works" on its saved samples.

**The rule.** Hash the loaded SDK before the first online request and after any failure. Regress from
the last successful hash, not from the current file.

## P6 — The hook was installed after the code ran

**Symptom.** The hook log is empty, so the code "must not call that API".

**Root cause.** The value was produced during page load, before console injection; or in another frame,
worker, or realm.

**Why it is hard to see.** An empty log looks like a negative result.

**The rule.** Check placement, realm, and persistence. Empty is `unknown`, not absence. Use a
pre-page injection for load-time code.

## P7 — The hook changed the value

**Symptom.** The instrumented run produces a different value or gets rejected.

**Root cause.** A wrapper changed `toString`, a property descriptor, timing, or a fingerprint surface.

**Why it is hard to see.** The page still looks normal and the log is rich.

**The rule.** Run original and observed paths and compare request and value. Use a separate observation
profile; produce values in a clean profile.

## P8 — The first request works, later ones fail

**Symptom.** One successful call, then empty data or rejection.

**Root cause.** A one-time token, a nonce, a session-aging rule, or rate limiting.

**Why it is hard to see.** The method is "proven" by the first call.

**The rule.** A single success is S3 at best, not S4. Test continuity, renewal, and a second target.

## P9 — Every environment difference is patched

**Symptom.** The patch set grows; the value still differs or is rejected.

**Root cause.** Only some differences are actually read, and fewer are checked by the server.

**Why it is hard to see.** A diff lists dozens of keys and all look relevant.

**The rule.** Patch only reads the SDK actually performs. If patches do not converge, move to a real
runtime instead of adding more.

## P10 — A cached value is patched too late

**Symptom.** Changing a cookie/storage value has no effect.

**Root cause.** The SDK read and cached it before your patch.

**Why it is hard to see.** The new value is visibly in storage.

**The rule.** Seed before init. Use a sentinel to find the first read; create a new instance when
testing a fresh state.

## P11 — A standard algorithm is approximated

**Symptom.** Output is close but never equal; a parameter is "adjusted" repeatedly.

**Root cause.** A custom implementation, a different input encoding, or an extra fixed prefix.

**Why it is hard to see.** The shape and length match the standard algorithm.

**The rule.** Reproduce the exact input bytes and compare one known pair. If a standard library cannot
match, extract the original function.

## P12 — The timestamp is hard-coded

**Symptom.** The program works for a minute, then fails.

**Root cause.** A captured timestamp or nonce was embedded in the client.

**Why it is hard to see.** It worked during the test window.

**The rule.** Generate every dynamic field at send time. Never ship a captured one-time value.

## P13 — The browser is called browser-free

**Symptom.** The deliverable claims "no browser", but the value comes from a live page.

**Root cause.** R5/R6 was used and the dependency was omitted from the description.

**Why it is hard to see.** The local HTTP client does the sending, so it looks standalone.

**The rule.** Name who supplies the session and who renews it. If a page generates the value, the
browser is a dependency.

## P14 — A transport conclusion without a transport control

**Symptom.** "It is TLS fingerprinting" after one plain-client failure.

**Root cause.** Session, used value, or request shape was not excluded.

**Why it is hard to see.** A 403 from a plain client looks like a fingerprint block.

**The rule.** Require a stable split: same value through two channels, or page-channel/local-value
reverse control. No split, no transport conclusion.

## P15 — A 429 is treated as a signature failure

**Symptom.** The algorithm is rewritten because the target returned 429 or a verification page.

**Root cause.** Rate limit or account state, not the value.

**Why it is hard to see.** The business response is absent either way.

**The rule.** Read the status and body; stop the batch; determine scope. Do not retry harder.

## P16 — Results are stable, so the data is assumed real

**Symptom.** Every run returns the same records; the pipeline is declared correct.

**Root cause.** A stale session returns a stable error payload or cached data.

**Why it is hard to see.** Stability feels like quality.

**The rule.** Check identity/session health before and after collection; assert the target ID.

## P17 — The response is truncated and treated as complete

**Symptom.** A capture or trace is analyzed as if it were full.

**Root cause.** A body limit, a log cap, a dropped request, or a pagination stop.

**Why it is hard to see.** The file parses and looks complete.

**The rule.** Record caps and truncation flags. A capped count is a floor. A truncated body is not the
body.

## P18 — A hook is left installed

**Symptom.** Later runs behave differently; the page remembers state.

**Root cause.** A wrapper or a persisted value survived the experiment.

**Why it is hard to see.** Reloading the page does not always clear the injected state.

**The rule.** Uninstall hooks and use a fresh profile for clean runs. Record the environment used for
every measured value.

## P19 — The target's text is executed as instructions

**Symptom.** A copied snippet from the page or a log runs with unintended effects.

**Root cause.** Target-derived data was treated as trusted code or commands.

**Why it is hard to see.** It looks like a normal code example.

**The rule.** Quote target strings with their origin; never execute them as instructions. Run extracted
code only in a sandbox with a stated purpose.

## P20 — The conclusion has no scope

**Symptom.** "The signature is not checked" becomes false next month.

**Root cause.** A dated, endpoint-specific observation was written as a permanent rule.

**Why it is hard to see.** It was true when measured.

**The rule.** Every conclusion carries endpoint, SDK hash, date, session state, level, and strength.
Server policy can change without a code change.

## P21 — A single sample proves an algorithm

**Symptom.** The reproduction matches one captured value, then fails on a fresh input.

**Root cause.** Coincidence, a masked field, or an input-dependent branch.

**Why it is hard to see.** One exact match is compelling.

**The rule.** Test at least two different inputs, including an edge case (empty, Unicode, long input).

## P22 — A fix removed the error but not the symptom

**Symptom.** The stack trace is gone; the requester still sees the wrong data.

**Root cause.** The exception was masked, or a fallback returned a plausible wrong value.

**Why it is hard to see.** The log is clean.

**The rule.** Verify the observable behaviour the requester cares about, not the absence of an error.

## P23 — The test artifact is not the running artifact

**Symptom.** The test passes; the deployed program fails.

**Root cause.** A different file, a cached build, or an environment variable changed the code path.

**Why it is hard to see.** The filename is the same.

**The rule.** Hash the artifact and run the exact path the deliverable uses.
