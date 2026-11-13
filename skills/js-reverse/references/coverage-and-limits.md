# Coverage and limits

**What this answers:** what this skill can honestly promise, how strongly each route is backed, and what
it deliberately does not cover. **When to load this:** before committing to a deliverable, or when the
request is outside the measured surface.

## Strength labels

- **observed** — a command was run and its output is recorded.
- **inferred** — follows from a documented mechanism or a neighbouring measurement, but the step itself
  was not executed here.
- **unverified** — assumed or reported elsewhere, not reproduced in this record.
- **unknown** — nothing here covers it. Missing evidence, never a negative result.

A claim is only as strong as its weakest link. "The field is not checked" from a single endpoint on one
day is not a universal statement.

## Covered by exercised mechanisms

The repository's scripts are tested offline with synthetic fixtures: triage, value classification,
request diffing, token inspection, environment diffing, baseline hashing, and bounded folding. These
tests prove the scripts run and produce the documented shape. They do **not** prove a route works on
your target.

The methodology in the references is drawn from public write-ups and the following reference material:

- standard front-end crypto patterns (MD5/SHA/HMAC/AES/DES/RSA/RC4/XOR/Base64 variants);
- DevTools breakpoint, call-stack, scope, and override workflows;
- XHR/fetch/cookie/JSON/crypto/jQuery/WebSocket hooks;
- obfuscator.io-style string arrays, control-flow flattening, eval packers, AST rewrite order;
- JSVMP recognition and four observation axes;
- vm/jsdom environment emulation and read-difference patching;
- WASM loading and wrapper conventions;
- V8 cached-data/`.jsc` header layouts, version-hash recovery, and the patched-d8/View8 route;
- controlled online experiments, signature source isolation, and version baselines;
- webpack module extraction and browser-runtime routes.

## Covered by documented routes (inferred)

These are documented in the references but not measured end-to-end in this repository against a live
target: page-generated-value delivery, full jsdom convergence on a hardened fingerprint SDK, JSVMP
source taps, WASM custom-algorithm recovery, and transport fingerprint experiments. Treat them as
routes with a stated procedure, not as a guarantee.

## Dependencies this skill does not ship

- a JavaScript engine (Node) for extracted code;
- a browser or Playwright for browser evidence;
- a proxy/capture tool;
- `pycryptodome`, `cryptography`, `requests`, `curl_cffi` for some reproduction paths;
- a patched d8 and View8 (or equivalent) for `.jsc` disassembly and decompilation;
- Babel packages for AST rewriting;
- a target, a session, and authorization.

The Python scripts use the standard library only. Missing optional tools are reported by
`scripts/doctor.py`; they are not silently assumed.

## Not covered

- **Defeating a server-side authority.** If the server owns the decision, no client change produces the
  data legitimately.
- **A general-purpose JSVMP decompiler.** The skill traces and runs VMs; it does not claim to recover
  every bytecode program.
- **A general-purpose obfuscator.** The AST section is a pipeline and safety discipline, not a bundled
  rewriter.
- **Bypassing human-verification controls** where the authorization does not allow it.
- **Guarantees across browser versions, sites, or dates.** Fingerprints and server policy change.
- **Native app, APK, mini-program internals.** Those are handoffs; a `.jsc` blob is covered up to
  recovered JavaScript, but carving bytecode out of a custom `.node`/PE structure is not. See
  `references/handoff-boundaries.md`.

## Honesty rules

- A route that was not run is labelled `unverified`, not described as working.
- A missing tool is named, not replaced by a weaker method silently.
- A search that found nothing states its coverage; it does not conclude absence.
- A result measured on one build, account, or day states that scope.
- An artifact is hashed; a filename is not identity.
