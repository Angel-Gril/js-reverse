# Browser runtime — running the original SDK, and when to stop

**What this answers:** how to use a real engine without pretending it is browser-free, and how to make
a page-generated value or in-page request a deliberate deliverable. **When to load this:** emulation
does not converge, the environment is the algorithm, or the target binds the request to a live page.

## Four real-runtime routes

| Route | What runs | What you provide | What you claim |
|---|---|---|---|
| R4 original SDK in a real engine | the page's own code | a session and state inputs | browser required |
| R5 page-generated value | page produces, local client sends | a live page/session | browser required for value only |
| R6 in-page request | page sends the request | a live page | browser required end to end |
| R2/R3 fragment/emulation | extracted code | a JS runtime | no browser |

R4 is not "no browser". R5 is not "no browser". Write the dependency down.

## Locating the entry

Load the page normally, then enumerate non-built-in globals:

    Object.getOwnPropertyNames(window).filter(k => {
      try { return typeof window[k] === 'function' && !/native code/.test(window[k].toString()); }
      catch { return false; }
    })

Also check objects the SDK exposes: `window.SDK`, `window._config`, module exports assigned to a
global. If the entry is inside a closure, expose it with a source rewrite or a hook, and record the
modification.

Known input shape is mandatory. Call the entry with the same URL, body, and state the page uses. A
different entry produces a different value even when the algorithm is the same.

## State replay

Before calling, capture:

- cookies from the browser store (including HttpOnly);
- local/session storage keys the SDK reads;
- timezone, locale, and clock;
- any initialization response (challenge, config, seed);
- the page URL and referrer.

Restore state **before** loading the SDK. If the SDK caches on first read, patching after init has no
effect.

## Lifecycle

- **Seed, then init.** Cookies/storage first, SDK construction second.
- **One instance per session.** A new login may require a new instance.
- **Invalidate on navigation.** Old references, timers, and values may belong to a dead document.
- **Do not replay a one-time value.** Generate a fresh one for each request.

## R5: page-generated value, local send

This is the practical ceiling when the browser is needed only for the value.

1. Locate one function that produces all linked fields, not separate functions for sign, nonce, and
   timestamp.
2. Capture an **unused** value (generated but not sent). Verify it is absent from the network record.
3. Send it with a local HTTP client and assert S3.
4. If the page re-signs when you use its own channel, send through a clean realm (a new iframe's native
   fetch) or use the local client.
5. Record who supplies and renews the session; the program is not standalone.

## R6: in-page request

Only when the request is bound to the page's transport, origin, or client state. Automate the page,
trigger the action, and read the response. The deliverable is a browser program, and the dependency is
part of the contract.

## Browser evidence contract

A capture is evidence only if it is complete and attributable.

- **Associate by request object, not URL.** Concurrent requests to one endpoint can share a URL; use the
  capture's request ID/handle for the body and headers.
- **Check completeness before analysis.** A stop call returns before future requests; inspect pending
  request/response counts, `body_state`, and any dropped-request counter. A truncated body is not the
  body. Record the cap.
- **Distinguish the two truncations.** A response body may be truncated at capture and again at read;
  `max_body_size=-1` does not recover bytes that were never saved.
- **First run without hooks.** Record the normal request/response. A challenge or a first-screen script
  can run before a console paste; use a pre-page injection for load-time code.
- **World and frame are part of the address.** A hook in the top page does not see an iframe's or a
  worker's globals. Read the same world/frame back, and record it.
- **Hook lifecycle.** Registration is not installation; `pending` is not captured. Empty logs are
  `unknown`, not absence. Remove hooks and reload before a clean value-production run.
- **Source rewrite health.** `files_rewritten > 0` only says the bytes changed. Check that the rewritten
  script parses, that the runtime marker exists, and that the output is unchanged.
- **Snapshot semantics.** A value collected at trace stop is a snapshot, not the value at event time.

## RPC bridge

When the value must be produced in a live page, expose one function instead of a whole automation
script:

1. Pick the entry that produces all linked fields, not separate sign/nonce/timestamp calls.
2. Register a local-only RPC (WebSocket or loopback HTTP) that calls it with the complete input.
3. Bind to `127.0.0.1`, require a token, and do not expose arbitrary `eval` to the network.
4. Report liveness separately: port listening, client registered, call succeeded, value accepted.
5. Invalidate references on disconnect, navigation, or document replacement; do not replay non-idempotent
   actions.
6. State who supplies the browser and who renews the session. This is R5/R6, not a browser-free client.

## Browser automation notes

- Use a real profile for value production and a separate profile for observation.
- Do not inject hooks into the value-production profile unless the experiment proves they do not change
  the value.
- Wait for a business signal, not a fixed sleep. Fixed sleeps hide races and make failures look random.
- Capture the response body and the business fields; a successful navigation is not data.
- Record the browser version, engine, and locale; fingerprints depend on them.

## When the browser route is the honest answer

Choose it when:

- the value depends on canvas/WebGL/audio/layout that cannot be reproduced faithfully;
- the SDK checks realm identity or native object identity;
- the server binds the value to a live document or transport;
- the cost of emulation exceeds the cost of running a browser.

Do not choose it because emulation is hard. Do not reject it because "protocol-only" sounds better. The
deliverable sentence decides.
