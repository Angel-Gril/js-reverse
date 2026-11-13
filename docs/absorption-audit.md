# Absorption audit — what came from where

This page answers a narrow question: **which reference material was absorbed into the skill, and which
was deliberately not**. It is maintenance documentation, not part of the installed skill.

## Method

Every non-binary file under `.ref/` was grouped by project. Each group was classified as:

- **absorbed** — the method, tables, or workflow are represented in `skills/js-reverse/references/`;
- **partial** — the general method is represented, but tool-specific or target-specific detail was not
  copied;
- **case-specific** — the file is a target case, a solver, or a UI; only its reusable scenario category
  was used;
- **out of scope** — another discipline (APK native/kernel/dex, Web pwn, crypto/misc, AI), or a binary
  asset. Copying it would add noise, not coverage.

## Source groups

| Source group | What it is | Status | Destination |
|---|---|---|---|
| `.ref/js1.md` | response decryption with AES/CryptoJS | absorbed | `skills/js-reverse/references/crypto-and-encoding.md`, `skills/js-reverse/references/dynamic-debugging.md`, `skills/js-reverse/references/worked-examples.md` |
| `.ref/js2.md` | debugger bypass, pagination signature, dynamic code, execjs | absorbed | `skills/js-reverse/references/anti-debug.md`, `skills/js-reverse/references/signature-analysis.md`, `skills/js-reverse/references/obfuscation-and-ast.md`, `skills/js-reverse/references/delivery.md` |
| `.ref/js3.md` | end-to-end workflow, MD5/RSA, RPC, hooks, AST, overrides | absorbed | `skills/js-reverse/references/problem-routing.md`, `skills/js-reverse/references/crypto-and-encoding.md`, `skills/js-reverse/references/hooking.md`, `skills/js-reverse/references/browser-runtime.md` |
| `.ref/Hello-CTF/docs/hc-web/js_reverse.md` | DevTools, crypto location, webpack, AST, CTF examples | absorbed | `skills/js-reverse/references/recon.md`, `skills/js-reverse/references/dynamic-debugging.md`, `skills/js-reverse/references/bundles-and-webpack.md`, `skills/js-reverse/references/obfuscation-and-ast.md` |
| `.ref/Hello-CTF/docs/hc-web/js_sandbox.md` | Node `vm`/`vm2` escape | absorbed as a handoff | `skills/js-reverse/references/handoff-boundaries.md` |
| `.ref/Hello-CTF/docs/hc-reverse/JavaScript.md` | empty page | no content | — |
| other `.ref/Hello-CTF` docs | Pwn, Web, Crypto, MISC, AI, event data | out of scope | — |
| `.ref/hello_js_reverse_skill/references/problem-routing.md` | success levels, failure layers, route ladder, chains | absorbed | `skills/js-reverse/references/problem-routing.md` |
| `.ref/hello_js_reverse_skill/references/controlled-experiments.md` | control group, gates, cross matrix, result classes | absorbed | `skills/js-reverse/references/controlled-experiments.md` |
| `.ref/hello_js_reverse_skill/references/signature-source-isolation.md` | used/unused values, freshness, binding | absorbed | `skills/js-reverse/references/signature-analysis.md` |
| `.ref/hello_js_reverse_skill/references/version-tracking.md` | identities, conclusion format, regression | absorbed | `skills/js-reverse/references/version-tracking.md` |
| `.ref/hello_js_reverse_skill/references/crypto-patterns.md` | hash/HMAC/AES/DES/RSA/RC4/XOR/Base64/sign patterns | absorbed | `skills/js-reverse/references/crypto-and-encoding.md` |
| `.ref/hello_js_reverse_skill/references/obfuscation-guide.md` | OB/CFF/eval/AAEncode/JJEncode/JSFuck/AST | absorbed | `skills/js-reverse/references/obfuscation-and-ast.md` |
| `.ref/hello_js_reverse_skill/references/hook-techniques.md` | XHR/fetch/cookie/JSON/crypto/eval/jQuery/WebSocket plus native surfaces | absorbed | `skills/js-reverse/references/hooking.md` |
| `.ref/hello_js_reverse_skill/references/anti-debug.md` | debugger, DevTools, toString, timing, environment checks | absorbed | `skills/js-reverse/references/anti-debug.md` |
| `.ref/hello_js_reverse_skill/references/environment-patch.md` | vm/jsdom/WASM/jQuery/XHR environment | absorbed | `skills/js-reverse/references/environment-emulation.md`, `skills/js-reverse/references/wasm.md` |
| `.ref/hello_js_reverse_skill/references/jsdom-env-patches.md` | concrete jsdom patch catalog | absorbed (generalized) | `skills/js-reverse/references/environment-patches.md` |
| `.ref/hello_js_reverse_skill/references/jsvmp-analysis.md` | JSVMP recognition, four axes, variants | absorbed | `skills/js-reverse/references/jsvmp.md` |
| `.ref/hello_js_reverse_skill/references/jsvmp-source-instrumentation.md` | source-level tap workflow, hot keys, stage compare | absorbed | `skills/js-reverse/references/jsvmp.md` |
| `.ref/hello_js_reverse_skill/references/path-a-four-tools.md` | four-tool JSVMP method | absorbed | `skills/js-reverse/references/jsvmp.md` |
| `.ref/hello_js_reverse_skill/references/path-b-env-emulation.md` | six-step jsdom environment replay | absorbed | `skills/js-reverse/references/environment-emulation.md`, `skills/js-reverse/references/environment-patches.md` |
| `.ref/hello_js_reverse_skill/references/original-sdk-runtime.md` | entry, runtime choice, state replay, sentinel | absorbed | `skills/js-reverse/references/environment-emulation.md`, `skills/js-reverse/references/browser-runtime.md` |
| `.ref/hello_js_reverse_skill/references/browser-evidence-contract.md` | capture completeness, world/frame, lifecycle, offline verify | absorbed (tool-neutral) | `skills/js-reverse/references/browser-runtime.md`, `skills/js-reverse/references/hooking.md` |
| `.ref/hello_js_reverse_skill/references/transform-validation.md` | rewrite levels, counterexamples, evidence | absorbed | `skills/js-reverse/references/obfuscation-and-ast.md` |
| `.ref/hello_js_reverse_skill/references/general-collection.md` | collection, pagination, resume, baseline | absorbed | `skills/js-reverse/references/delivery.md` |
| `.ref/hello_js_reverse_skill/references/analysis-scenarios.md` | cookie attribution, response encryption, challenge, font, WebSocket | absorbed | `skills/js-reverse/references/scenario-recipes.md`, `skills/js-reverse/references/hooking.md` |
| `.ref/hello_js_reverse_skill/references/protocol-analysis.md` | TLS/HTTP2/header/CORS/rate | absorbed | `skills/js-reverse/references/protocol-and-transport.md` |
| `.ref/hello_js_reverse_skill/references/opaque-token-analysis.md` | envelope, layout, batch comparison | absorbed | `skills/js-reverse/references/signature-analysis.md` |
| `.ref/hello_js_reverse_skill/references/task-preflight.md` | first-task checks, invalidation | absorbed | `skills/js-reverse/references/task-preflight.md` |
| `.ref/hello_js_reverse_skill/references/common-pitfalls.md`, `troubleshooting.md` | misdiagnoses and first-divergence checks | absorbed | `skills/js-reverse/references/pitfalls.md`, `skills/js-reverse/references/problem-routing.md` |
| `.ref/hello_js_reverse_skill/references/phase-details.md`, `workflow-overview.md` | phase workflow | partial: the workflow lives in SKILL.md | `skills/js-reverse/SKILL.md` |
| `.ref/hello_js_reverse_skill/references/mcp-cookbook.md`, `mcp-tool-reference.md`, `mcp-tools.json` | Camoufox MCP contract | not absorbed: tool-specific | — |
| `.ref/hello_js_reverse_skill/references/agent-validation.md`, `real-source-cases.md` | eval design and public case execution | partial: evals skeleton only | `skills/js-reverse/evals/evals.json` |
| `.ref/hello_js_reverse_skill/cases/` | site-specific cases | case-specific: patterns only | `skills/js-reverse/references/pitfalls.md`, `skills/js-reverse/references/scenario-recipes.md` |
| `.ref/hello_js_reverse_skill/templates/`, `scripts/` | runnable Node/Python templates and tools | reimplemented, not copied | `skills/js-reverse/templates/`, `skills/js-reverse/scripts/` |
| `.ref/jQuery-hook/` | jQuery event location | absorbed | `skills/js-reverse/references/hooking.md` |
| `.ref/page-redirect-code-location-hook/` | `onbeforeunload`/location redirect tracing | absorbed | `skills/js-reverse/references/anti-debug.md` |
| `.ref/rsa-libs/` | RSA formats, pair verification, library behavior | absorbed (concepts) | `skills/js-reverse/references/crypto-and-encoding.md` |
| `.ref/js-reverser/` | sliders, captcha, WebSocket, case code | case-specific: scenario categories only | `skills/js-reverse/references/scenario-recipes.md`, `skills/js-reverse/references/handoff-boundaries.md` |
| `.ref/apk-reverse/skills/apk-reverse/references/jsvmp-recovery.md` | stack/register JSVMP recovery | absorbed | `skills/js-reverse/references/jsvmp.md` |
| `.ref/apk-reverse/skills/apk-reverse/references/js-ast-deobfuscation.md` | AST pipeline, safe rewrites, detection | absorbed | `skills/js-reverse/references/obfuscation-and-ast.md` |
| `.ref/apk-reverse/skills/apk-reverse/references/vmp-differential-analysis.md` | Dex VMP known-plaintext differential | out of scope: dex-specific | boundary discipline only |
| other `.ref/apk-reverse` refs | Android native, kernel, dex, Frida, packers | out of scope | — |
| binary assets, images, PDFs, lockfiles | screenshots, sample images, dependency locks | out of scope | — |

## Pass 2 — JSC and V8 bytecode (current `.ref` snapshot)

| Source group | What it is | Status | Destination |
|---|---|---|---|
| `.ref/v81.md` | Node 9.4 / V8 9.4 bytenode case: loader, custom d8 patch, recursion guard, constant-pool printing | absorbed (method) | `skills/js-reverse/references/jsc-and-v8-bytecode.md`, `skills/js-reverse/references/worked-examples.md` |
| `.ref/v82.md` | Electron `.node` blob carving, V8 10.4 version-hash brute force, v8dasm build, View8 | partial: carving stays native; header/version/decompile method absorbed | `skills/js-reverse/references/jsc-and-v8-bytecode.md`, `skills/js-reverse/scripts/jsc_header.py` |
| `.ref/v84.md` | V8 bytecode format, header offsets, `Version::Hash`, build args, disassembly, limits | absorbed | `skills/js-reverse/references/jsc-and-v8-bytecode.md`, `skills/js-reverse/scripts/jsc_header.py` |
| `.ref/v85.md` | V8 12.8 API changes for `loadjsc`, `Tagged<>` casts, depth guard, corrupt-object checks | absorbed | `skills/js-reverse/references/jsc-and-v8-bytecode.md` |
| `.ref/v87.md` | Node 9.4 case: sanity-check bypass, TLS guard, BFS flat worklist, handle lifetime, string escaping | absorbed | `skills/js-reverse/references/jsc-and-v8-bytecode.md` |
| `.ref/README.md` | Electron CTF case: damaged `app.asar`, `main.jsc`/`preload.jsc`, constant pool, `Proxy`-mutated exports | case-specific: scenario category only | `skills/js-reverse/references/worked-examples.md` (Example 5), `skills/js-reverse/references/jsc-and-v8-bytecode.md` |
| `.ref/jsc2js/README.md`, `patches/`, `View8/`, `public/version.json` | patched d8 coverage, patch policy, View8 CLI, version index | partial: commands and constraints referenced, not vendored | `skills/js-reverse/references/jsc-and-v8-bytecode.md` |
| `.ref/jsc2js/tools/`, `build_*.py`, `tests/` | build orchestration and CI for the toolchain | out of scope: tool maintenance, not analysis method | — |

### What changed in the skill

- A new reference, `references/jsc-and-v8-bytecode.md`, covers recognition, both header layouts, version
  recovery, matching d8 builds, decompilation, and verification.
- A new script, `scripts/jsc_header.py`, parses the header and brute-forces the version tuple. It is
  tested against a Node-generated `cachedData` fixture (V8 13.6.233.17).
- The route is wired into `SKILL.md`, `routing.md`, `plan.py` (`recover-jsc`), and `capabilities.py`
  (`d8`).
- The decompilation steps are `unverified`: no d8/View8 run was performed here. Only header parsing and
  hash recovery are `observed`.

## What is deliberately not copied

1. **Target identity and wire parameter family names.** Recognition is structural; a parameter name is
   a hint, not proof, and names drift between builds.
2. **Tool-specific MCP contracts.** The skill is tool-agnostic; the same judgements work with DevTools,
   a proxy, Playwright, or another capture tool.
3. **Site-specific cases and solver code.** Cases are used as scenario categories; no target code,
   captcha solution, or credential is shipped.
4. **APK native/kernel/dex material.** Only the JavaScript-relevant JSVMP and AST documents apply.
5. **UI code and third-party vendored libraries.** RSA concepts and key formats are absorbed; the React
   demo and bundled libraries are not.
6. **V8 patch source and CTF solver code.** The patch policy is summarised (which checks to keep and
   which identity checks to bypass); the C++ diffs and the challenge solver are not reproduced. A
   patched d8 is an external tool, not part of this skill.

## Known deltas

- The `hello_js_reverse_skill` MCP reference is much more detailed on capture flags and tool
  return shapes. This skill keeps the evidence contract (pending, truncation, world/frame, lifecycle)
  but not the exact tool parameters.
- The jsdom patch catalog is generalized; function-by-function code templates live upstream.
- The slider/captcha material is deliberately protocol-level. A solver is not part of this skill.
- No live target was used to re-verify any absorbed method. See
  `skills/js-reverse/evidence/known-limitations.md`.
- The JSC/V8 bytecode route has only its header arithmetic measured. The d8/View8 decompilation path is
  documented from the reference material and is `unverified` in this repository.
- The 6-field/7-field header split is inferred from the V8 12+ patches that read the read-only snapshot
  checksum. No pre-12 `.jsc` was available to confirm the older layout; the parser reports which layout
  fits and refuses to claim a bound when neither does.

## Bottom line

All **JS-relevant method documents** in `.ref` have a destination in the skill. Not every file is
copied: tool contracts, target cases, binaries, and non-JS APK material are intentionally excluded.
That is "absorbed by method", not "every byte reproduced". The current snapshot's JSC material is
covered up to the decompilation boundary; native container carving remains a handoff.
