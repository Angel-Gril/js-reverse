# Dynamic debugging — locating the value at runtime

**What this answers:** how to find the function that turns plaintext into the value, without reading a
minified bundle line by line. **When to load this:** static reading has stopped paying, the trigger is
unclear, or a value differs between browser and local.

## Start from the request, not the source

The fastest route is: find the request, break on it, walk the stack backwards, and stop at the frame
where the value changes. This works on minified, bundled, and obfuscated code because it does not
depend on names.

### Breakpoint families

| Breakpoint | Use it when | Notes |
|---|---|---|
| XHR/fetch URL substring | you know the endpoint but not the code | stops before the request leaves |
| Event listener (click/submit) | the action is a button or form | follows the real event path |
| Line breakpoint | you have a candidate source location | formatting and source maps help |
| Conditional breakpoint | the function runs often | condition on the target value, parameter, or count |
| Script-first-statement | code runs on load and hooks are too late | pair with local overrides |
| DOM mutation | the value is written into an input | find the writer, not the reader |

### The call-stack walk

1. Break where the value appears in the request (or just before send).
2. In the Call Stack, select frames from the request side inward.
3. Find the boundary frame: the caller has plaintext, the callee returns ciphertext, or the local
   variable changes from one form to the other.
4. Record the function's inputs, outputs, `this`, closure variables, and the exact source URL/hash.
5. Step into the next frame only after the boundary is found. Do not wander.

If the call stack is all framework code, break on the native setter instead: `XMLHttpRequest.send`,
`fetch`, `HTMLInputElement.value` setter, `document.cookie` setter, or `WebSocket.send`.

## Read the scope, not the source

The debugger's Scope panel shows local, closure, and global bindings. The useful values are often not
arguments: a key, IV, salt, or fixed prefix sits in a closure several frames up. Expand closures and
record the value before it is transformed.

For minified code, names mean nothing but **string literals do not disappear**. Search globally for:

- the parameter name (`sign`, `m`, `token`, `password`);
- library markers (`CryptoJS`, `JSEncrypt`, `setPublicKey`, `SubtleCrypto`);
- encodings (`btoa`, `atob`, `fromCharCode`, `charCodeAt`);
- error text and business codes.

## Local overrides and source maps

If a script runs before you can hook it, or the target checks its own source, use DevTools Local
Overrides to serve an edited copy. Keep the original hash and the edited hash; an override is a
modified target, and later results must say so.

Source maps restore names and modules when available. A missing map is not protection. If the map is
present but the browser does not load it, fetch it directly and verify it belongs to the same build.

## Async, workers, and frames

- **Async stacks** are often incomplete. Enable async stack traces, or set the breakpoint on the
  native API instead of the caller.
- **Workers** have their own DevTools target and their own globals. A value produced in a worker will
  not appear in the page scope.
- **Iframes** have separate realms. A hook installed in the top page does not see an iframe's
  `fetch`, and vice versa.
- **Service workers** may serve stale code. Check the registration and update it before debugging.

## When the value differs under fixed input

Find the **first divergent intermediate**, not the final value:

1. Capture the browser's input to the outermost function.
2. Capture the same input locally.
3. Compare each intermediate in order. The first mismatch names the real difference.
4. Classify it: environment read, time/random, iteration order, encoding, library version, or a
   different entry point.

A final mismatch with identical intermediates usually means a post-processing step (encoding, padding,
case, URL escaping) rather than a wrong algorithm.

## Debugging hygiene

- Reload between experiments; a stale breakpoint or hook contaminates the next run.
- One change per run. Record the run number.
- Do not leave "pause on exceptions" on when the target uses exceptions for control flow.
- If a breakpoint never hits, confirm the code is actually loaded and executed; a source file in the
  tree may be dead code.
- If pausing changes behaviour, the target detects the debugger; go to `references/anti-debug.md` and
  prefer observation that does not pause.
