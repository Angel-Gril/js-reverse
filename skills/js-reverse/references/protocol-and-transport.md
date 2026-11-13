# Protocol and transport — excluding the network honestly

**What this answers:** when a browser/local difference really belongs to TLS, HTTP/2, headers, or rate
limits, and which experiment supports that conclusion. **When to load this:** the page passes, the
local client fails, and session and value differences are already excluded.

## Do not start with TLS

The common first guess is wrong in the other direction often enough to be useless. Exclude cheaper
causes first:

1. the value is used or expired;
2. the session differs (HttpOnly cookie, certificate expiry, account state);
3. the request shape differs (header set/order/casing, body encoding, query ordering);
4. the target has a rate/risk policy.

Only then test transport.

## The transport experiment

Use the same unused value in different channels and the same channel with different values:

| | real new value | local value |
|---|---|---|
| page channel | control | reverse control |
| TLS-impersonating client | forward control | candidate |
| plain HTTP client | plain control | candidate |

Interpretation:

- only the local value fails everywhere -> the value is the problem;
- only the plain client fails -> transport is a candidate;
- the page channel passes with a local value but the plain client fails -> transport is likely;
- both fail -> the control is not valid, or two gates are closed.

A single failure on a plain client is not proof. The page-channel/local-value cell is what separates
"the value is fine" from "the channel is required".

## TLS fingerprint

Servers can distinguish clients by JA3/JA4, ALPN, cipher order, extensions, and HTTP/2 settings. A
normal HTTP library has a different fingerprint from Chrome.

Signals:

- the same request works through the browser but fails through every plain client;
- a 403/empty response with no business code;
- the failure disappears when the client is a browser-impersonating one.

Options:

- Python `curl_cffi` with a browser profile;
- Node `undici` with explicit TLS options (still not a full browser fingerprint);
- a real browser for the request (R6);
- a capture-and-replay proxy (only if the value is not bound to the connection).

Record the exact profile/version. "curl works" is not a transport conclusion unless the control shows
the difference is the channel.

## HTTP/2

Some endpoints require HTTP/2 or behave differently on HTTP/1.1. Check the protocol in the browser's
Network panel (column may need enabling). Python `httpx` and Node `http2` can speak HTTP/2, but header
order and pseudo-header details still differ.

## Headers that matter

- **User-Agent** — often checked; keep it consistent with the TLS profile and the claimed browser.
- **Referer/Origin** — required on some POSTs and CORS preflights.
- **Accept-Language**, **sec-ch-ua** — fingerprint-consistent values.
- **Content-Type** — must match the actual body encoding.
- **Custom headers** — one endpoint may require them; another may reject them. Verify per endpoint.

Do not copy every header from the browser. Extra headers can be a gate too. Remove in groups and
record the result.

## CORS and preflight

A browser preflight (`OPTIONS`) is not the business request. If a local client skips it, the server may
still accept the request, or may reject a missing `Origin`. Record whether the target expects a
preflight and which headers it allows.

## Rate, quota, and risk

- Keep a request budget per batch.
- Stop on the first unexplained rejection; classify it before retrying.
- A few successes followed by blocks can be asynchronous scoring.
- Do not rotate identities or accelerate to "get past" a limit. That is both ineffective and outside
  the authorization boundary.

## WebSocket

WebSocket has its own handshake and framing. Capture:

- the upgrade request (cookies, origin, subprotocol);
- frame type (text/binary), length, and opcode;
- the first business frame and the response frame;
- ping/pong and reconnect behaviour.

A value inside a binary frame needs a decoder before it can be analyzed. Do not treat a WebSocket
message as an HTTP body.

## Closing rule

A transport conclusion requires a stable split between two channels with the same value, and the same
split must not be explained by session or request shape. If no split exists, write "transport not
established" and move on.
