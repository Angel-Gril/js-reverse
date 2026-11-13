# Environment emulation — making an SDK run outside its page

**What this answers:** why an extracted SDK fails or produces a rejected value, how to find the reads
that matter, and when to stop patching and move to a real runtime. **When to load this:** the SDK
crashes locally, produces a different value, or only works when the page is present.

## The principle: patch reads, not everything

A browser environment is too large to fake. Patch only what the SDK actually reads, and prove each read
at runtime. A patch set that grows without new evidence is not converging; it is a sign that the route
is wrong.

Three evidence levels, kept separate:

1. **Observed difference** — the browser and local values differ.
2. **Actual read** — the SDK reads this property during the run.
3. **Server check** — the target rejects the value because of it.

Only level 2 justifies a patch. Only level 3 proves that patch matters.

## Choose the runtime by what the SDK reads

| Runtime | Strength | Weakness | Use when |
|---|---|---|---|
| Node `vm` with hand stubs | light, no extra dependency | prototypes and native surfaces are far from a browser | the fragment needs few globals |
| jsdom | more complete DOM | `toString`, prototypes, layout, and performance differ | moderate environment dependence |
| SDK-specific runtime | convenient for that ecosystem | only that ecosystem; version-sensitive | the SDK family is confirmed |
| real browser engine | closest semantics | still needs state input; heavier | prototypes, layout, or fingerprints matter |

Do not choose the strongest runtime by default. Choose by the reads the SDK actually makes.

## Declare the original input

"Fixed input produces the same value" is meaningless until "input" is defined. List what the
implementation may consume: request, environment, time, randomness, config, initial state. A derived
value (a VM intermediate, a precomputed hash) is a debugging assertion, not an input: feeding it to the
implementation and matching the output does not prove the algorithm was reproduced.

If fixing one mutable source still changes the output, another state source is uncontrolled. That is a
finding about the input set, not evidence that the algorithm cannot be reproduced.

## State replay

Seed only the state the SDK reads, with the semantics it expects:

| State | Preserve | Common gap |
|---|---|---|
| cookies | Domain, hostOnly, Path, Secure, SameSite, HttpOnly, expiry | string import loses attributes; `document.cookie` cannot see HttpOnly |
| storage | named get/set, enumeration, `getItem`/`key`/`length`, both layers | `Object.keys` empty; assignment becomes a plain property |
| geometry/focus | outer/inner size, position, `visualViewport`, `hasFocus` | defaults instead of a snapshot |
| DOM hit-testing | `elementFromPoint` and layout boxes | empty document returns null |
| performance | navigation, resource, mark, measure, paint entries and details | only a navigation entry |
| page identity | referrer, title, URL origin | a target URL paired with a snapshot from another page |

Snapshot, request template, and cookies must be from the same page and moment. If an item is missing,
stop; do not fill it with an empty array or a default. That produces a complete-looking, changed
environment.

## Step 1: determine the entry and the input

Call the same entry the page calls, with the same input shape. If the SDK exposes a global function,
enumerate non-built-in globals after load and look for an encrypt/sign/getToken-like export. If the
entry is inside a closure, expose it through a hook or a source rewrite, and record that you did.

## Step 2: collect the real environment

Before writing stubs, capture the browser's values for the properties the SDK reads. A broad snapshot
is cheap; a blind copy of every property is not useful. Record:

- user agent, platform, languages, vendor, hardware concurrency, device memory;
- screen, viewport, device pixel ratio, color depth;
- timezone and locale;
- `navigator.plugins`, `mimeTypes`, `webdriver`, `chrome`, `permissions`;
- canvas/WebGL/audio outputs if the value changes with them;
- storage/cookie state that the SDK reads.

`python scripts/envdiff.py browser.json local.json` reports missing, extra, and value differences,
and ranks keys that are commonly read by fingerprint code.

## Step 3: build the smallest sandbox

Node `vm` with a plain object is enough for an SDK that only needs standard JS plus a few globals:

    const vm = require('vm');
    const sandbox = { window: null, self: null, globalThis: null, document: {...},
                      navigator: {...}, location: {...}, screen: {...},
                      setTimeout, setInterval, clearTimeout, clearInterval,
                      console, Buffer, TextEncoder, TextDecoder };
    sandbox.window = sandbox;
    sandbox.self = sandbox;
    sandbox.globalThis = sandbox;
    vm.createContext(sandbox);
    vm.runInContext(code, sandbox, { timeout: 5000 });

Add only what the error trace proves is needed. Keep a manifest of every stub and why it exists.

## Step 4: the patches that matter most

The concrete patch catalog (native `toString`, automation flags, tags, navigator/chrome, layout, API
stubs, and the order to apply them) is `references/environment-patches.md`. The list below is the
priority summary; load that file when a patch is actually needed.

When the value depends on fingerprinting, these are the usual real reads:

- `Function.prototype.toString` on native methods — a stub that prints `function () { [native code] }`
  in the exact native form;
- `navigator.webdriver` — false, and consistent with the rest of the profile;
- `navigator.plugins`/`mimeTypes` — a realistic array, not an empty one;
- `window.chrome` — a coherent object, not a bare `{}`;
- `Object.prototype.toString` tags and `Symbol.toStringTag` — constructors must look like their host
  counterparts;
- canvas/WebGL/audio — only if the value changes when they change; a fake canvas hash is worse than a
  missing one;
- `document.hasFocus`, layout metrics, `performance.timing` — plausible values, not zeros.

Do not patch a property merely because it exists. A property the real browser leaves `undefined` should
stay `undefined` locally too.

## Step 5: lifecycle and caching

Many SDKs read a value on first use and cache it. Patching after initialization has no effect.

- Order: new context → complete seed → load the SDK → initialize → produce a value.
- Run a sentinel: produce one value, change the seeded item from outside, produce again. If the output
  or an intermediate does not change, the SDK cached it on first read; a new instance is required.
- Decide instance granularity from the sentinel: create a new instance when one-time state exists,
  reuse only when it does not.
- Check state before and after value production (cookie count, storage keys, performance entries) and
  record what the SDK itself wrote.
- For a long-lived process, decide the instance lifetime. A new session may need a new SDK instance.
- Do not reuse a one-time value across requests.

## Step 6: internal and end-to-end verification

1. Inside the sandbox, call an internal function and compare its intermediate output with the browser's.
2. Call the public entry with a fixed input and compare the final value.
3. If the final value differs, find the first divergent intermediate.
4. Send a fresh local value through a local HTTP client and assert the business response.

Passing step 2 is S1. Only step 4 is S3.

## When to stop patching

Move to a real runtime (R4) when:

- patches keep growing without a new read;
- a required semantic cannot be expressed (realm identity, exotic host objects, real timers, real
  layout);
- every static value matches but the server still rejects the value;
- the SDK detects Node or instrumentation and changes behaviour.

A real engine is not a defeat. It is the honest route when the environment is the algorithm.

## Node.js detection

Remove or mask `process`, `module`, `require`, `global`, and `Buffer` when the SDK checks for Node.
But do not remove them from your own harness; isolate the SDK in a context that does not expose them.
Record which globals were hidden.

## Common failure modes

| Symptom | Likely cause | Check |
|---|---|---|
| `undefined.call` / cannot read property | a missing object or wrong prototype | follow the call chain; do not stub the throwing line |
| value differs only in one segment | one environment read or a time/random input | compare intermediates |
| value differs every run | random/nonce or time is part of the algorithm | fix the inputs, then compare |
| value matches but is rejected | unobserved environment read, or session binding | read-difference plus a control |
| page works, local works, server rejects | server policy or transport | `references/problem-routing.md` |
| patches work once then fail | cached state or a consumed one-time value | new instance and fresh seed |
