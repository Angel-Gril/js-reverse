# Known limitations

- No end-to-end measurement against a live target. Scripts are tested with synthetic fixtures.
- The obfuscation scanner detects and extracts; it does not rewrite JavaScript. AST rewriting needs
  Node plus the Babel packages, which this repository does not ship.
- The JSVMP route is documented as observation and execution, not as a general decompiler.
- The JSC/V8 bytecode route is documented, not measured: no d8 or View8 run is recorded. Header parsing
  and version-hash recovery are measured on a Node-generated fixture. Decompiled JavaScript is
  approximate and can be wrong when the d8 tag or embedder build flags do not match.
- A version-hash match identifies a V8 version tuple, not a Node/Electron build. Flag hash, snapshot
  identity, and runtime behaviour still decide whether the blob loads.
- Environment emulation is a read-difference discipline, not a guarantee that a hardened fingerprint
  SDK converges in jsdom.
- Browser routes require a browser and a session; they are never described as browser-free.
- Transport conclusions require the controlled experiment in
  `skills/js-reverse/references/protocol-and-transport.md`; the skill does not ship a TLS
  impersonation stack.
- Human-verification controls are not bypassed; authorization and target terms still apply.
- A green structural gate proves consistency, not correctness.
