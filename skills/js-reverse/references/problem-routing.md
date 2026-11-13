# Problem routing — which layer failed, and what to do next

**What this answers:** the diagnosis order that keeps a local success from being mistaken for a
server-accepted result. **When to load this:** a value is rejected, a batch fails, a page/local
comparison disagrees, or you are about to blame the transport.

## Success has four levels; a lower level does not imply a higher one

| Level | Meaning | Evidence that counts | Evidence that does not |
|---|---|---|---|
| S1 generated | the local artifact is structurally valid | shape, length, checksum, decode | "it returned a value" |
| S2 accepted | the server did not reject it | no business error, no challenge page | HTTP 200 |
| S3 target hit | the response is the data that was asked for | ID, page cursor, price, account field | non-empty response |
| S4 sustainable | multiple targets, repeated runs, renewal, next day | measured batches | one success, offline equivalence |

Report the level you actually reached. Most "it works" claims in this domain are S1 or S2.

## Failure has six layers; a symptom does not name its layer

| Layer | Question | Common impostors |
|---|---|---|
| transport | did the request arrive, and was its client shape treated differently? | timeout, proxy, certificate, TLS, HTTP/2 |
| session | is the credential valid now, and what is it bound to? | cookie, token, expiry |
| request shape | are URL, method, parameters, headers, and encoding exactly right? | extra/missing fields, casing, ordering |
| dynamic value | is the value fresh, unused, and from the right source? | replay of a used value, local value |
| runtime | does the SDK read the same environment and state as the baseline? | missing API, cache, init order |
| server policy | is the account, rate, quota, or risk state the cause? | code-external behaviour |

Server policy is observed only indirectly, so it is excluded last. The same 403, empty body, or error
code can come from any layer. Only a controlled experiment assigns a layer.

## Diagnose from heavy to light; deliver from light to heavy

For diagnosis, first prove the action works through the most realistic path, then remove one
dependency at a time and re-verify. The first removal that breaks S3 identifies the dependency.

For delivery, choose the route with the fewest dependencies that still reaches S3. The two directions
are not contradictory: diagnosis wants certainty, delivery wants low cost. Starting from the lightest
route makes a failure ambiguous — you cannot tell whether the route is wrong or the baseline was
already broken.

## The route ladder

| Route | Method | Main dependency | Stop here when | Move up when |
|---|---|---|---|---|
| R0 omit | the server does not check the field; do not send it | none | S3 survives removal | another endpoint/date fails |
| R1 pure algorithm | reproduce with Node/Python crypto | language standard library | fixed input matches and a new input reaches S3 | state or environment is part of the algorithm |
| R2 fragment | extract the function into `vm`/`execjs` | a JS runtime | the fragment is self-contained and reaches S3 | it needs DOM, storage, or broad globals |
| R3 emulation | run the SDK under jsdom/vm and patch reads | patch maintenance | the patch set is small and reaches S3 | patches do not converge, or a correct value is still rejected |
| R4 real runtime | run the original SDK in a real engine | runtime plus state input | state is obtainable and reaches S3 | the state exists only in a long-lived page |
| R5 page-generated | a real page generates an unused value; local HTTP sends it | a live browser | cost is acceptable | the transport itself is bound to the page |
| R6 in-page request | the page sends the request | a browser | the user accepts the dependency | none |

- Default delivery is an R0–R2 browser-free program **if the evidence supports it**, not by assumption.
- R5 is also a diagnostic ceiling: even when the goal is R1, use R5 once to prove the upper bound.
- R4/R5 still need a session. Say who supplies the cookie and who renews it; never call them
  "browser-free".
- Do not reverse an algorithm merely to reverse it. The goal is an accepted value.

## Chain A — is this parameter even checked?

1. Replay one successful request unchanged. If it fails, it contains a one-time or freshness value;
   go to Chain C.
2. Remove groups in order: suspected signature fields, then headers, then cookies. One group per run.
3. If S3 still holds, take R0 and stop. Record the endpoint and date.
4. Do not carry a conclusion from another endpoint or client to this one. Gates differ.

Close with the minimum field set, a success sample, and the applicable endpoint/version/date.

## Chain B — the server rejects the value

1. Classify the outcome first: `not_sent`, `transport_error`, `rejected`, `accepted`, `target_ok`.
2. Restore the control with the page's own path. If the control fails, stop attribution.
3. Run the standard three groups: A (real request), A2 (frozen template plus a new real value), B
   (same frozen template plus the local value). Interpret with the table in
   `references/controlled-experiments.md`.
4. Re-read the actual sent request to confirm only the claimed variable changed.

## Chain C — the browser passes and local fails with the same headers

Exclude in increasing cost:

1. the value is used or expired — switch to an unused value;
2. session difference — HttpOnly cookies, certificate expiry, export from the browser store;
3. request shape — compare headers, order, casing, encoding, and raw body;
4. transport — send an unused value through the page channel, a TLS-impersonating client, and a plain
   client, and run the reverse pairing (local value through the page channel).

Only a stable split between those pairings supports a transport conclusion. If no single variable
flips, suspect two parallel gates and use the cross matrix.

## Chain D — it worked before

1. Compare the SDK URL and hash the page loads now with the local copy. Sync before the first online
   request.
2. Regress from the last successful baseline, not from the current failure.
3. If the SDK changed, create a new version record and re-run Chain A. Old conclusions do not inherit.
4. If the SDK is unchanged but behaviour changed, the server policy changed. Date the old conclusion.

## Chain E — a local value is generated but rejected

1. Confirm the entry point matches the page's entry point; compare an intermediate value if there are
   several.
2. Record a read-difference: what the SDK reads, what the baseline environment provides, what the local
   environment provides. Keep the three evidence levels separate — observed difference, actual SDK read,
   server-verified check.
3. Test lifecycle: the SDK may cache a value on first read. Use a sentinel to find the first read, then
   decide when to seed and how long an instance lives.
4. Fix only reads with evidence. Calibrate offline, then run a bounded online check.
5. If a combination works, write "the combination works"; attribution to one member needs an ablation.

## Chain F — the SDK will not run locally

1. Follow the call chain to the missing object. The throwing line is rarely the first cause.
2. Add only objects the SDK actually reads, with the real prototype shape and method position.
3. If patches do not converge, move to R4. "Do not converge" means several steps produce no new
   evidence. Semantics a normal JS object cannot express (realm identity, exotic host objects) are also
   a signal to move up.
4. Passing locally is only S1. Next is Chain B.

## Chain G — obfuscation or a VM blocks location

1. Ask whether you need to understand it. If the entry can be called and the original SDK runs, skip
   the internals.
2. If you must understand it, find the I/O boundary first, then choose static deobfuscation, hooks,
   interpreter instrumentation, or environment replay.
3. If the server ships different obfuscated code per session, static work does not survive; run it
   instead.
4. Validate rewritten code by behaviour, not readability. A readable view is not equivalent code.
5. If the value carries a random mask, switch to token/envelope analysis.

## Chain H — one succeeds, a batch fails

This is an S4 problem and usually not an algorithm problem.

1. Correlate failure with count, time, account, target, and session age.
2. Isolate one dimension at a time: more targets, then continuity, then next day.
3. A few successes followed by blocks can be asynchronous scoring, not accumulated fingerprint drift.
4. Respect the target's cooldown. On rejection, stop the batch; do not retry faster.

## Chain I — observation itself is the problem

1. An empty log is not negative evidence. Check world, frame, hook lifetime, caps, and coverage.
2. Run original and instrumented paths and compare method, URL, headers, body length, response,
   exceptions, call order, and counts. Record "consistent", "interfered", or "unknown". Any uncomparable
   item makes it unknown.
3. Keep the observation environment separate from the value-production environment. A wrapper may
   persist state.
4. A timeout caused by observation does not prove the target detects hooks.

## Chain J — slow

Split scheduling wait, runtime initialization, value generation, network, and parsing. Reuse context
and connections only after confirming the SDK has no one-time state.

## Chain K — rate limit, verification, or account restriction

1. Stop the batch and preserve responses and session evidence.
2. Determine the smallest scope: account, exit, session, or all paths.
3. The target decides whether a verification appears. Recovery uses the target's accepted flow and may
   require the user.
4. Re-verify the original target to S3. A normal-looking page is not recovery.
5. Adjust pacing and batch size; do not bypass or rotate identities to gamble.

## Closing format

At the end of any chain, write all five lines:

    Reached: S? (list the levels not reached)
    Route: R?, external dependency: who provides the session, who renews it
    Scope: endpoint / SDK version and hash / date / account or session state
    Strength: observed / supported / excluded / proven; variables still unfixed
    Invalidates when: what change forces re-verification
