# Hooking — observing a running page without rewriting it

**What this answers:** where to inject, what to wrap, how to keep the observation from changing the
target, and how to read the result. **When to load this:** the value's source is unclear, a native API
must be watched, or a cookie/header appears without an obvious writer.

## Injection timing is the first decision

A hook must exist before the code it observes. Three placements, in increasing interference:

1. **Before page scripts** — a browser extension, a preload script, a proxy-injected response, or the
   automation tool's init script. This is the only placement that sees load-time code.
2. **After load, before the action** — paste into the console, then trigger the business action. Fine
   for values produced by clicks and later requests.
3. **After the value exists** — only for investigation; it cannot explain how the value was made.

If the page reloads between hook and action, the hook is gone unless the injection is persistent.
Record which placement was used; a missing log from placement 2 is not evidence that the code did not
run.

## Templates

Generate a ready-to-paste file with:

    python scripts/hookgen.py --type xhr --target /api/login --out runs/hooks.js
    python scripts/hookgen.py --type cookie --out runs/cookie-hook.js
    python scripts/hookgen.py --type all --out runs/all-hooks.js

The generator covers the templates below. Keep the generated file next to the capture; a hook without
its target/URL is unreproducible.

### XHR

Wrap `open`, `setRequestHeader`, and `send`. Store method/URL/headers on the instance, then log them
with a stack. This captures the value at the last JS-controlled point.

### fetch

Wrap `window.fetch`; clone the `Request` before reading the body, because a body can be consumed only
once. Log URL, method, headers, and body text. Do not await a clone in a way that changes timing unless
you record that you did.

### document.cookie

Define the property on `Document.prototype`, not on the instance, and keep the original descriptor.
Log every set with a stack. This distinguishes JavaScript writes from `Set-Cookie`; compare with the
network response headers before attributing the cookie.

### JSON, base64, and string construction

Wrap `JSON.stringify`, `JSON.parse`, `btoa`, `atob`, `String.fromCharCode`, and
`String.prototype.charCodeAt`. JSVMP and custom encoders lean on these; the first occurrence of the
plaintext or the final value often appears here.

### Crypto library entry points

After identifying the library, wrap its actual API: `CryptoJS.AES.encrypt/decrypt`,
`CryptoJS.MD5`, `JSEncrypt.encrypt`, or `crypto.subtle.digest/encrypt`. Log the key/IV arguments and
the return. A wrapper on a name that the page never calls produces a clean, meaningless log.

### eval and Function

Wrap `eval` and the `Function` constructor to capture dynamically generated code. Read-only logging is
usually safe; replacing the code is a semantic change and must be validated.

### jQuery events

jQuery stores handlers outside the native listener. Hook `$.fn.on` (and the shorthand methods) to map
element + event to the real callback, or use a userscript that exposes the handler as a global. This is
the practical way to find a handler behind `jQuery`'s wrapper.

### WebSocket

Wrap `WebSocket.prototype.send` and the `message` event. Binary frames need a decoder before they are
readable; record the frame type and length first.

## Additional surfaces

| Surface | Hook | Why |
|---|---|---|
| Canvas/WebGL | `HTMLCanvasElement.prototype.toDataURL`, `getImageData`, WebGL `readPixels` | fingerprint collection; log the call and stack, not a replacement |
| Navigator | getters on `Navigator.prototype` for UA, platform, plugins, webdriver | see exactly which property the SDK reads |
| Timers | `setTimeout`, `setInterval` | detect delayed self-checks and challenge loops; log delay and callback source |
| Property access | `Object.defineProperty` / `Proxy` on a suspected global | locate the first read and the writer; visible to a target that checks descriptors |
| Window globals | setter on a suspected name | catch assignment of a signature/token without polling |
| Form submit | `HTMLFormElement.prototype.submit`, `requestSubmit` | catch values written into inputs before a native POST |

Do not hook a surface merely because it exists. Each wrapper can change a fingerprint; record which
ones were installed and compare an original run with the observed run.

## Cookie attribution

A cookie can be written by three paths; attribute each name separately:

1. **Server** — `Set-Cookie` in the response. If the cookie is HttpOnly, JavaScript did not write it.
2. **JavaScript** — a `document.cookie` set. Hook `Document.prototype`, keep the original descriptor,
   and log the stack.
3. **Storage-bridge** — a value copied from localStorage/sessionStorage by JS, sometimes on a timer.

Run the network capture and cookie hook together, trigger the business action, and compare timestamps.
A cookie present in both channels is seed + update, not one writer. Do not reverse JS for a cookie that
only appears in `Set-Cookie`.

## Hook hygiene

- **Preserve the original descriptor and `toString`.** Some targets check whether a native function
  still looks native. A wrapper that changes `Function.prototype.toString` output is detectable.
- **Call the original with the same `this` and arguments.** `apply(this, arguments)` is the default.
- **Do not hold a lock or await inside a hot path** unless the experiment explicitly measures timing.
- **Keep the observation environment separate from value production.** A wrapped canvas/WebGL/audio API
  can change the fingerprint and persist state.
- **Uninstall and reload** when done. A leftover hook contaminates the next run.

## Reading the result

A log line is not a finding. For each captured item record:

- the exact API, arguments, return, and stack;
- the source URL and script hash;
- whether the call happened once or repeatedly;
- whether the value also appears in the outgoing request;
- whether disabling the hook changes the value.

If a hook captures nothing, check placement, realm/frame, whether the page replaced the API after your
hook, and whether the target uses a different API (for example `sendBeacon` or an iframe). An empty log
is `unknown`, not proof of absence.
