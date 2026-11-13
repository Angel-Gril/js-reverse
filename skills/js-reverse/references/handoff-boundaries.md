# Handoff boundaries — when the question is not a JS question

**What this answers:** how to recognise that the problem belongs to another layer or discipline, and
what to hand over. **When to load this:** server authority, native app, mini-program, sandbox escape,
or a request to build something that is not a Web client.

## Server authority

If the server decides whether the user may see the data, and the client only renders a response, no
JavaScript change produces the data legitimately. Signs:

- removing the client check does not reveal the content;
- the response contains a flag, an empty list, or a signed refusal;
- the content is rendered from server-issued data that the client cannot forge.

Hand off with the evidence: request, response, business code, and what was tried. Do not present a
client-side bypass as a server-side result.

## Native app / APK

A WebView may host JS, but the signing code can be in Java/Kotlin, native code, or a bridge. Hand off to
an APK/native analysis skill when:

- the JS calls `JSBridge`, `webkit.messageHandlers`, or a custom scheme;
- the bundle is served by the app, not the page;
- the value appears only after a native callback.

## Mini-program

Mini-program bundles have their own runtime, APIs, and packaging. The browser environment model does not
apply directly. Hand off to the mini-program skill; this skill can still analyze an extracted JS bundle,
but not the runtime.

## Node sandbox escape / CTF

The `vm` module is not a security boundary, and `vm2` has known escape classes. That is a different
discipline from Web API reverse. If the task is "escape this sandbox and read the flag", hand off to the
relevant CTF/Node security material. Do not mix a sandbox escape into a client-signing analysis.

## Native/desktop client

Electron, CEF, or a desktop WebView may expose Node APIs or native addons. If the JS ships as V8
cached bytecode (`.jsc`, bytenode, a `cachedData` loader), use
`references/jsc-and-v8-bytecode.md`: header parsing, version recovery, and disassembly up to
approximate JavaScript are covered. What stays a handoff:

- carving a blob out of a custom `.node`/PE/ELF container;
- repairing or unpacking an `app.asar` whose index is deliberately damaged beyond single-entry
  extraction;
- native addons, anti-cheat, and code-signing checks.

Record the boundary and the hash of the blob you extracted.

## Transport and network operations

TLS fingerprinting, proxy rotation, and rate-limit strategy are network operations. This skill provides
the controlled experiment to decide whether transport is the cause; it does not provide evasion
infrastructure. If the answer is "use a browser-impersonating client", that is a dependency to state,
not a guarantee.

## Legal and authorization boundary

Only work on your own systems or systems you are authorized to test. A target's terms, robots policy,
and local law still apply. If the request is to bypass a human-verification control or to access data
without authorization, stop and say so. The skill's methods are for learning, research, and authorized
security testing.

## Handoff format

    What is established: <the layer and the evidence>
    What is not: <the part this skill cannot own>
    Next discipline: <native / server / network / CTF / legal>
    Artifacts: <capture, hash, command, response>
