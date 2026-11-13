# Routing

**What this answers:** where to go next. The entry point keeps only what must be one hop away (a
symptom, and the gates); every lookup table lives here, so a session pays for the inventory once, when a
route has been chosen.

**When to load this:** immediately after classifying the target and choosing a route, then again when a
script or reference needs to be found. Open only the row's target.

**Registering a new file:** adding anything under `references/` or `scripts/` means adding a row here.
The routing gate fails an unregistered file, because an inventory that has drifted from the directory
reads as complete and is worse than none.

## Symptom index (mirror of the entry point)

| What you observe | Load first |
|---|---|
| A request carries `sign`/`token`/`m` and nobody knows where it comes from | `references/signature-analysis.md` |
| The page works, the local client fails with the same headers | `references/problem-routing.md` |
| HTTP 200 contains a business error, empty data, or an error page | `references/problem-routing.md` |
| The local value has the right shape but is rejected | `references/environment-emulation.md` |
| jsdom differs on `toString`, plugins, chrome, tags, or layout | `references/environment-patches.md` |
| The control group itself fails | `references/controlled-experiments.md` |
| One variable was changed and nothing flipped | `references/controlled-experiments.md` |
| The same construction works sometimes and fails other times | `references/controlled-experiments.md` |
| Browser passes, local fails, and only the transport differs | `references/protocol-and-transport.md` |
| It worked last week and now does not | `references/version-tracking.md` |
| The extracted SDK crashes locally on a missing property | `references/environment-emulation.md` |
| The SDK runs but its value is not accepted | `references/environment-emulation.md` |
| Fixed input produces a different value in the browser and locally | `references/dynamic-debugging.md` |
| The value carries a random mask and cannot be compared byte for byte | `references/signature-analysis.md` |
| The code is unreadable but not obviously a VM | `references/obfuscation-and-ast.md` |
| The source ships as `.jsc`, a bytenode loader, or a base64/brotli cached-data blob | `references/jsc-and-v8-bytecode.md` |
| A V8 cached-data blob is rejected on version, source, flag, or snapshot hash | `references/jsc-and-v8-bytecode.md` |
| A d8 disassembly stops after a few functions or crashes on a constant pool | `references/jsc-and-v8-bytecode.md` |
| One call receives a huge string literal plus an array of globals | `references/jsvmp.md` |
| A large file is dominated by a `while/switch` dispatcher | `references/jsvmp.md` |
| Two nearly identical interpreter functions exist and only one appears to run | `references/jsvmp.md` |
| A hook is installed but captures nothing | `references/hooking.md` |
| Installing a hook changes the request or the value | `references/hooking.md` |
| An infinite `debugger` loop blocks the session | `references/anti-debug.md` |
| DevTools opens and the page redirects or blanks itself | `references/anti-debug.md` |
| A first-screen challenge runs before the business page | `references/anti-debug.md` |
| A cookie appears and it is unclear whether HTTP or JavaScript wrote it | `references/hooking.md` |
| The response body is encrypted or encoded | `references/crypto-and-encoding.md` |
| The code contains a public key, `JSEncrypt`, or a very long integer | `references/crypto-and-encoding.md` |
| The algorithm lives in a `.wasm` module | `references/wasm.md` |
| Text is rendered through a custom font or glyph map | `references/scenario-recipes.md` |
| The business protocol runs over WebSocket | `references/scenario-recipes.md` |
| A slider, captcha, or behavioural score gates the request | `references/scenario-recipes.md` |
| The bundle is a webpack module table | `references/bundles-and-webpack.md` |
| One request succeeds and a batch starts failing | `references/problem-routing.md` |
| A single run is much slower than expected | `references/problem-routing.md` |
| 429, a verification page, or an account restriction appears | `references/problem-routing.md` |
| You are about to conclude "it must be server-side" | `references/problem-routing.md` |
| You are about to publish notes, a script, or a screenshot | `references/desensitization.md` |
| The task has run long and you are unsure what is proven | `references/long-task-discipline.md` |
| A documented command does not run, or a tool "is missing" | `scripts/doctor.py` |
| A fix removed the error and the requester still sees the symptom | `references/pitfalls.md` |
| A verification passed, but you cannot say what would have failed without it | `references/pitfalls.md` |
| You need to know what this skill does not cover before promising anything | `references/coverage-and-limits.md` |

## Reference index

Load one file, not the shelf. The "load it when" column is the point of this table: a reference loaded
at the wrong moment costs context and answers nothing.

| File | Load it when |
|---|---|
| `references/recon.md` | first contact: which request matters, which scripts load, what the build is, and what a success response contains |
| `references/worked-examples.md` | a familiar shape needs a concrete order: response decryption, signed pagination, jQuery form, webpack module |
| `references/problem-routing.md` | a value is rejected or a batch fails: success levels, failure layers, route ladder, closing format |
| `references/dynamic-debugging.md` | locating the producing function at runtime: breakpoints, call stack, scope, overrides, first divergence |
| `references/hooking.md` | observing a native API or property: injection timing, templates, hook hygiene, reading logs |
| `references/anti-debug.md` | debugger loops, DevTools detection, timing/integrity checks, redirect on detection |
| `references/crypto-and-encoding.md` | a hash, ciphertext, signature, public key, or encoded blob must be identified and reproduced |
| `references/signature-analysis.md` | deciding whether a parameter is checked, finding its input/output, source isolation, freshness and binding |
| `references/obfuscation-and-ast.md` | minification/obfuscation beyond names: string arrays, flattening, packers, AST pass order and safe rewrites |
| `references/jsvmp.md` | literal + dispatcher: recognition, call-first, A/B/C depth, stack vs register reading, base64/varint/ZigZag loader, ISA extraction, JS traps |
| `references/jsc-and-v8-bytecode.md` | `.jsc`/bytenode/Electron bytecode: header layout, version-hash recovery, matching d8, View8, verification |
| `references/environment-emulation.md` | an SDK must run in Node/jsdom: read-difference, minimal patches, lifecycle, stop conditions |
| `references/environment-patches.md` | concrete jsdom/Node patch candidates: native `toString`, automation flags, tags, navigator/chrome, layout, API stubs, patch order |
| `references/wasm.md` | the algorithm is in a `.wasm`: exports/imports, memory, wrapper glue, Node harness |
| `references/browser-runtime.md` | emulation does not converge or a page-generated value is the deliverable: R4/R5/R6 |
| `references/protocol-and-transport.md` | TLS/HTTP2/header/rate-limit suspicion: the experiment that separates channel from value |
| `references/controlled-experiments.md` | designing an online batch: experiment sheet, gates, three groups, cross matrix, result classes |
| `references/version-tracking.md` | the target is long-lived or changed: identities, conclusion format, regression |
| `references/delivery.md` | building the runnable client: route choice, templates, invariants, validation, pagination |
| `references/scenario-recipes.md` | dynamic cookie, response encryption, challenge, WebSocket, font, slider, worker, iframe, WebView |
| `references/bundles-and-webpack.md` | webpack/Vite module extraction, loader + dependencies + environment stubs |
| `references/pitfalls.md` | before building, and whenever a result is puzzling |
| `references/coverage-and-limits.md` | before promising a result: what is covered and what is not |
| `references/evidence-summary.md` | citing a capability: conclusion, strength, and where the evidence lives |
| `references/desensitization.md` | before publishing notes, scripts, screenshots, or cases |
| `references/handoff-boundaries.md` | server authority, native app, mini-program, sandbox escape, transport operations, legal boundary |
| `references/long-task-discipline.md` | a task spans many runs or days: live record, budget, drift controls |
| `references/task-preflight.md` | first entry into a task, or after a browser/session/SDK change |
| `references/routing.md` | this file: the symptom, reference, and script inventory |

## Script index

Every Python script is standard-library only, accepts explicit paths, and prints a bounded summary. Run
`--help` for the authoritative interface.

| Script | What it does |
|---|---|
| `scripts/doctor.py` | probe Python, Node, browsers, Playwright, and optional crypto/HTTP packages; report routes this host can take |
| `scripts/capabilities.py` | capability registry used by `doctor.py`: atoms, requirements, detection, and next step |
| `scripts/plan.py` | turn an intent into required capabilities, first steps, references, and limits |
| `scripts/js_triage.py` | triage a JS file or directory: hash, size, libraries, endpoints, crypto calls, string arrays, VMP signals; recognises a `.jsc` container |
| `scripts/crypto_id.py` | classify a value by shape and encoding, test standard hash candidates, emit reproduction notes |
| `scripts/deob_scan.py` | detect obfuscation families, extract candidate string tables and wrappers, report (no rewrite claim) |
| `scripts/hookgen.py` | generate runnable XHR/fetch/cookie/JSON/crypto/eval/jQuery/WebSocket hook scripts |
| `scripts/envdiff.py` | compare browser and local environment snapshots; report missing/extra/value diffs and ranked keys |
| `scripts/request_audit.py` | field-level diff of two captured requests with redaction and allow/must-change checks |
| `scripts/token_inspect.py` | inspect token batches: envelope, entropy, length, position variability, XOR alignment |
| `scripts/baseline.py` | create/check a manifest of SDK files with SHA-256 and identity metadata |
| `scripts/fold.py` | bounded summary of a large JSON/JSONL/text record; complete record retained |
| `scripts/jsvmp_loader_decode.py` | decode a jsvmp literal through base64 → varint → ZigZag and report the integer stream |
| `scripts/jsc_header.py` | parse a V8 cached-data/.jsc header and recover the version tuple by bounded brute force |
| `scripts/scan_leaks.py` | scan the tracked surface for tokens, cookies, keys, emails, and private addresses before publishing |

## Sub-indexes

| Path | What it holds |
|---|---|
| `skills/js-reverse/templates/` | runnable Node/Python request clients, a vm sandbox, and paste-ready browser hooks |
| `skills/js-reverse/evals/evals.json` | with-skill/without-skill cases, currently unexecuted |
| `skills/js-reverse/evidence/` | machine-readable capability matrix and known limitations |
