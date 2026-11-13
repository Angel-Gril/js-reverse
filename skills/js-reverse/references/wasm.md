# WASM — when the algorithm lives in a compiled module

**What this answers:** how to identify the module, find the exported function, satisfy its imports, and
call it from a normal runtime. **When to load this:** the page fetches or instantiates a `.wasm` file,
or the JS is only glue around a WebAssembly export.

## Identify the boundary

Signals:

- `fetch(... .wasm)` followed by `WebAssembly.instantiate`/`instantiateStreaming`;
- `WebAssembly.Module`, `Memory`, `Table`, or `Global`;
- a small JS glue file with a large binary asset;
- `wasm-bindgen`, `emscripten`, `wasi_snapshot_preview1` import names.

Record the module URL, SHA-256, byte length, and the import object the page passes. The import object is
part of the algorithm: a missing import changes behaviour.

## Inventory exports and imports

    python scripts/js_triage.py --wasm module.wasm
    node -e "const m=new WebAssembly.Module(require('fs').readFileSync('module.wasm'));       console.log(WebAssembly.Module.exports(m));       console.log(WebAssembly.Module.imports(m));"

For each export, record name, kind (function/memory/table/global), and parameter/result types. The
signing entry is usually a function that takes a pointer and length into linear memory, or a small
number of integers.

## Call it directly

A minimal Node harness:

    const fs = require('fs');
    const bytes = fs.readFileSync('module.wasm');
    const module = new WebAssembly.Module(bytes);
    const instance = new WebAssembly.Instance(module, imports);
    const { memory, sign } = instance.exports;

    function writeString(s) {
      const buf = Buffer.from(s, 'utf8');
      const ptr = instance.exports.__malloc ? instance.exports.__malloc(buf.length) : 0;
      new Uint8Array(memory.buffer, ptr, buf.length).set(buf);
      return { ptr, len: buf.length };
    }

The exact allocation convention comes from the glue code, not from guesswork. Read the JS wrapper to
see how it writes input and reads output.

## wasm-bindgen and Emscripten

- **wasm-bindgen**: the JS glue constructs `Window`, `Document`, and other host objects and passes
  them as imports. A Node harness needs those classes, not just the wasm file. Strings are usually
  passed through `TextEncoder` and a pointer/length pair.
- **Emscripten**: look for `Module`, `_malloc`, `_free`, `ccall`, `cwrap`, and the
  `wasi_snapshot_preview1` imports. The generated JS contains the memory helpers; reuse it instead of
  reimplementing them.

If the wrapper is complex, run the wrapper in Node with a minimal environment rather than calling the
raw export. The wrapper is part of the module's contract.

## Output encoding

A wasm function often returns a pointer into memory, not a JS string. Read the glue to learn:

- whether the length is returned separately, stored at an offset, or NUL-terminated;
- whether the bytes are UTF-8, Latin-1, or binary;
- whether the output is base64/hex-encoded after the call.

A pointer read with the wrong length produces a plausible but wrong value.

## Verification

- Call the export with a known input and compare against a browser-generated value.
- Test a second input.
- If the value matches but is rejected, the issue is environment/session, not wasm.
- Record the module hash. A rebuilt module may keep the same exports and change the algorithm.

## When not to reverse the wasm

If the module is a standard crypto primitive (SHA, AES, RSA) and the wrapper passes a normal key, use a
normal library. Reverse the wasm only when the algorithm is custom, the key is embedded, or the module
is the only way to produce the value.

## Handoff

If the module is obfuscated or virtualized at the wasm level (custom bytecode interpreter inside wasm),
this reference stops at the boundary. The route is then a real-runtime call (R4) or a page-generated
value (R5), not a from-scratch devirtualizer.
