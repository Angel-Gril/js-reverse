# Scenario recipes

**What this answers:** the first concrete move for recurring Web-reverse situations that do not fit the
main crypto/obfuscation routes. **When to load this:** the symptom index points here.

## Dynamic cookie

1. Capture the response `Set-Cookie` and every JavaScript write to `document.cookie` in the same run.
2. Compare timestamps and values. If the cookie appears only in the response, it is server-issued; do
   not reverse JS for it.
3. If JS writes it, hook the setter, capture the stack, and locate the producer.
4. Check whether the cookie is HttpOnly. If it is, JavaScript did not write it.
5. Test reuse and expiry before building a refresh path.

A cookie can be both: the server seeds one and JS updates another. Attribute each name separately.

## Response encryption

1. Capture the raw response bytes and the parsed object the page renders.
2. Find the decode call: `JSON.parse`, `atob`, `decrypt`, a library API, or a custom function.
3. Hook the decoder's input and output once.
4. Reproduce with the same key/IV/mode; if it is RSA, the page may hold only the public key.
5. Validate on a second response, then on a fresh request.

If the response is encrypted with a session key delivered in the body, the key derivation is part of the
algorithm. Do not treat the key as a constant.

## First-screen challenge

The challenge runs before the business page; a normal navigation may load it and discard the cookied
state you needed.

1. Capture without hooks first: redirect chain, status codes, challenge URL, cookies set.
2. Solve or replay the challenge only through the target's accepted flow.
3. If the challenge produces a cookie, verify whether it is HTTP-set or JS-set.
4. If observation changes the challenge, use a real browser and a clean profile for value production.

Do not assume every challenge is anti-bot. Some are ordinary session bootstrap.

## WebSocket

1. Capture the handshake: URL, Origin, cookies, subprotocol.
2. Log frame type, opcode, length, and a hex preview for binary frames.
3. Identify the first business frame and the response correlation ID.
4. If frames are compressed or encrypted, find the codec before decoding the payload semantically.
5. Reconnect behavior matters: a token may be valid only for one connection.

## Font mapping

Text may be rendered from a custom font with shuffled glyphs.

1. Download the font and parse its `cmap`.
2. Compare glyph outlines or coordinates across builds; a mapping table is not stable forever.
3. Map rendered glyph IDs to characters using a known sample, then verify on a second page.
4. If the mapping is randomized per session, the font file is part of the response.

## Slider / captcha / behavioural score

These are often a separate subsystem, not the signing algorithm.

1. Determine whether the business request requires a token from the challenge, or only a normal session.
2. Capture the challenge request/response and the token it issues.
3. Test whether a valid token can be reused; if not, the challenge is per-action.
4. Do not build a solver as the first move. The honest route may be R5/R6, or a handoff to the user.
5. Respect the target's terms; bypassing a human-verification control is outside many authorizations.

## Web Worker

- The worker has its own global and its own `fetch`.
- Attach DevTools to the worker target, or inject the hook through the worker script's URL.
- Messages cross via `postMessage`; the value may be produced in the worker and only sent by the page.

## Iframe

- Each iframe is a separate realm; a top-page hook does not see it.
- Check the frame URL and whether it is same-origin.
- A cross-origin frame may require the automation tool's frame context, not a page-level console.

## WebView / mini-program

If the page is inside an app WebView or a mini-program runtime, the signing code may be in a bundle
served by the app, and the bridge may call native code. This is a handoff: see
`references/handoff-boundaries.md`. Do not assume browser APIs behave the same.

## Offline CTF checker

A CTF JavaScript challenge often has no server at all: one page, one checker, one flag.

1. Confirm in the Network panel that the checker does not call a backend. If it does, the flag may be
   server-side and the task is different.
2. Identify the comparison: a string equality, a hash, an XOR/Base64 transform, or a custom VM.
3. Reduce from the target backwards: for XOR, the operation is self-inverse; for Base64, decode; for a
   hash, the flag may be in the input space and recoverable only by brute force or a wordlist.
4. For a simple checker, replace the comparison with a print of the computed value and run it locally.
   Record that this is an instrumented copy, not the original program.
5. For a sandbox-escape challenge (`vm`/`vm2`), that is a different discipline: hand off to a Node
   security/CTF reference rather than mixing it into a client-signing analysis.

Do not over-generalize a CTF shortcut into a Web API claim. The target's acceptance is still the only
S3 evidence.

## Dynamic config / preload

Some SDKs fetch a config or seed before signing. If the first request after load works and later ones
fail, or the value changes before any user action, capture the bootstrap request and the initialization
order. Seed before init.
