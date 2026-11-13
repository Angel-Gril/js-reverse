# Environment patches — the concrete jsdom/node candidates

**What this answers:** which browser-vs-jsdom differences are worth patching, in what order, and which
patches are risky. **When to load this:** an SDK runs under jsdom/Node but its value differs or is
rejected, and the read-difference points at a missing or wrong host surface.

## Rule zero: patch only observed reads

A diff is a candidate, not a work item. Patch a property only when the SDK actually reads it and the
read differs from the baseline. A property the real browser leaves `undefined` must stay `undefined`
locally; over-patching is itself a fingerprint.

Keep three evidence levels separate: observed difference, SDK read, server check. Only the third proves
the patch matters; it is also the most expensive, so it is not required for every patch.

## Order of operations

1. Create the context and seed cookies/storage before anything loads.
2. Mark the host functions and prototypes that need a native-looking surface.
3. Patch prototypes before the SDK captures references.
4. Patch instance objects and values.
5. Load the SDK, initialize, then produce a value.
6. Re-run the environment diff and the internal-value comparison.

Patching after initialization often has no effect because the SDK cached the value on first read. Use a
sentinel: change a patched value after init and see whether the output changes.

## High-value candidates

| Area | Common jsdom/Node gap | Patch tactic | Risk |
|---|---|---|---|
| `Function.prototype.toString` | jsdom methods print their JS source | mark known natives, match jsdom source patterns, or override per function | high: changes function identity; detectable |
| `navigator.webdriver` | true or absent in automation | set false and keep `'webdriver' in navigator` consistent | medium |
| `navigator.plugins` / `mimeTypes` | empty arrays | build realistic arrays with the expected prototype and length | medium |
| `window.chrome` | missing or a bare object | coherent object with the properties the SDK reads | medium |
| `navigator.userAgentData` | missing or inconsistent with UA | derive brands/platform/mobile from the same UA | high if inconsistent |
| `Object.prototype.toString` tags | host objects report `[object Object]` | set `Symbol.toStringTag` and constructor names | high: prototype shape |
| `document.hasFocus` | always false/undefined | plausible value consistent with the page state | low |
| layout | zero sizes or missing boxes | plausible numbers; real layout only if the SDK needs it | medium |
| `performance` | only `navigation` entry | add resource/mark/measure/paint entries with consistent timing | medium |
| `screen` / window size | defaults | use the captured snapshot, not invented values | low |
| extension APIs | absent | add stubs only for methods the SDK calls | medium |
| Node globals | `process`, `module`, `require`, `global`, `Buffer` visible | isolate the SDK in a context without them | high if the harness leaks |

## Native-looking functions

The strongest detector is `fn.toString()`. jsdom's DOM methods are JavaScript functions, so their source
is visible. Three layers are commonly combined:

1. **Exact marking** — register known jsdom builtins in a `WeakSet`; return
   `function <name>() { [native code] }` for them.
2. **Source-pattern matching** — match the characteristic jsdom source shapes (access to
   `this._globalObject`, `const esValue =`, or the `this !==` guard) and normalize them too.
3. **Per-function override** — define a `toString` on the function object itself for high-value
   functions.

This is a patch, not a fidelity guarantee. It changes function identity and is detectable by a target
that compares descriptors or `toString` output against a known browser. Prefer a real runtime when the
SDK checks identity rather than text.

## Object tags and prototypes

`Object.prototype.toString.call(x)` and `x.constructor.name` are cheap checks. A reconstructed object
must answer with the expected tag, prototype chain, and method placement. `Symbol.toStringTag` alone is
not enough if the prototype chain is visibly a plain object. Prefer the real jsdom class where one
exists; reconstruct only the gaps.

## Navigator, UA, and CH

Fingerprint code cross-checks these:

- `navigator.userAgent` vs `navigator.appVersion` vs `userAgentData.brands`;
- `platform`, `vendor`, `languages`, `hardwareConcurrency`, `deviceMemory`;
- `plugins` length and the presence of named plugins;
- `window.chrome.runtime`, `chrome.loadTimes`, `chrome.csi`.

Make them consistent with one another and with the TLS/HTTP client. A patched UA with a Chrome-only API
set and a Firefox TLS profile is worse than an unpatched one.

## Canvas, WebGL, audio

These are hardware-linked and often collected as a fingerprint. A random or stubbed hash may be accepted
today and rejected later. Patch only when the SDK reads them and the value changes with them. Prefer
the real engine for the value-production run. A fake canvas that returns a constant is a strong signal
to a collector, not a neutral stub.

## Node feature removal

Do not delete `process`/`require` from your harness. Isolate the SDK in a context that never exposes
them, and record which globals were hidden. A global delete can break the loader before the SDK runs.

## Verification

- `python scripts/envdiff.py browser.json local.json` — list missing/extra/changed, ranked by common read
  sites.
- Call an internal SDK function and compare an intermediate value with the browser.
- Call the public entry with a fixed input and compare the final value.
- If both match but the server rejects, the problem is likely a read the diff did not capture, a
  lifecycle/caching issue, or a non-environment layer. Go back to `references/problem-routing.md`.

## Stop conditions

Stop patching when a new patch produces no new read evidence, when a required semantic cannot be
expressed in jsdom, or when static values match but the server still rejects. Move to R4 (real runtime)
rather than growing the patch pile.
