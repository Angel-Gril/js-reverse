# JSC and V8 bytecode — when the source ships as cached bytecode

**What this answers:** how to recognise a V8 cached-data blob, read its header, recover the V8
version, obtain a matching disassembler, and turn the listing into approximate JavaScript.
**When to load this:** the target ships `.jsc`, a bytenode loader, a base64/brotli cached-data
container, or an Electron app whose only code is bytecode. Not for a `.node` native addon whose
bytecode is embedded in a custom PE/ELF structure — carving that is a native task; start here once a
blob with the `0xC0DE` magic is in hand.

## Recognise the container

Signals in the loader or bundle:

- `Module._extensions['.jsc']`, `require('./x.jsc')`, `bytenode`;
- `new vm.Script(dummySource, { cachedData })` and `script.cachedDataRejected`;
- `v8.setFlagsFromString('--no-lazy')` / `'--no-flush-bytecode'`;
- a `.jsc` file that is raw binary, or base64 text wrapped around a brotli stream
  (`zlib.brotliDecompressSync`);
- `app.asar` with damaged headers or extra junk, where individual entries still extract.

A V8 serialized-code blob starts with a little-endian magic in the `0xC0DE` family. The low 16 bits
encode the external-reference table size, so the whole word differs between builds
(observed: `0xC0DE0689` on Node 24 / V8 13.6.233.17). Match the family, not one constant.

## Read the header before building anything

The header is a sequence of `uint32_t` fields. Two layouts appear in the reference material:

| Offset | Classic (6 fields, older tags) | Snapshot (7 fields, V8 12+ reference tags) |
|---|---|---|
| 0 | magic | magic |
| 4 | version hash | version hash |
| 8 | source hash | source hash |
| 12 | flag hash | flag hash |
| 16 | payload length | read-only snapshot checksum |
| 20 | checksum | payload length |
| 24 | payload begins | checksum |
| 28 | — | padding / payload begins |

Header size is 24 for the classic layout, and 28 or 32 for the snapshot layout depending on pointer
alignment. Do not assume one: derive it from `file_size - payload_length`. If no candidate matches,
the payload length is wrong or the file is not a complete blob; that is a header finding, not a
truncated-file guess.

A container that is base64 text around a brotli stream needs one decode before the header is
visible. The Python script is standard-library only, so use the same runtime the loader uses:

    node -e "const fs=require('fs'),z=require('zlib');fs.writeFileSync('sample.jsc',z.brotliDecompressSync(Buffer.from(fs.readFileSync('sample.b64','utf8'),'base64')))"

Then parse the result:

    python scripts/jsc_header.py sample.jsc
    python scripts/jsc_header.py sample.jsc --bruteforce
    python scripts/jsc_header.py sample.b64 --base64

Observed on a Node-generated `cachedData` buffer (V8 13.6.233.17): 336 bytes, 32-byte header,
payload length 304, bounds `32 + 304 = 336`, version hash `0xdc338cfa`. The version-hash algorithm
below reproduces that value, which is why the script can trust its own arithmetic.

## Recover the version tuple

The header stores `Version::Hash()`, not the text `major.minor.build.patch`:

    hash = hash_combine(hash_combine(hash_combine(hash_combine(
        0, mix32(major)), mix32(minor)), mix32(build)), mix32(patch)) & 0xFFFFFFFF

`mix32` is V8's 32-bit integer mix; `hash_combine` is the 64-bit MurmurHash variant from
`src/base/hashing.h`. The tuple is small enough to brute-force. Start with
`scripts/jsc_header.py --bruteforce`; it prints every candidate found in the stated ranges and
reports whether the search was exhaustive or hit `--time-limit`. Narrow `--major`, `--build`, or
`--patch` when the embedder's era is known; the full default ranges take seconds to tens of seconds.
If no tuple is found, the hash function or header layout may belong to a tag outside the ranges — that
is a coverage statement, not proof that the file is invalid.

A version match identifies a **tuple**, not a build. Node and Electron can share
`13.6.233.17` and still differ in flag hash, snapshot checksum, pointer compression, and patched
internals. The suffix in `process.versions.v8` (`-node.63`, `-electron.0`) is not part of the
hash. If two candidates collide, or if the build fails every check, use the flag hash and the
embedder version as the tie-breaker.

Ways to get the expected tuple without brute force:

- `node -p process.versions.v8` on the same runtime;
- Electron's `version` file, then the Electron release's V8 version;
- the `public/version.json` list in the reference `jsc2js` tree (a version index, not a guarantee
  that a prebuilt d8 exists).

## Get a disassembler for that exact tag

V8 has a disassembler, but `--print-bytecode` only prints code compiled from source. For a `.jsc`
you need a patched V8 that can call `CodeSerializer::Deserialize` and then
`BytecodeArray::Disassemble`. Two routes:

1. **Prebuilt patched d8** from the `jsc2js` project. Its README reports coverage from V8 5.1
   onward, with `d8-linux` / `d8-windows.exe` per tag (`unverified` here; no release was
   downloaded).
2. **Build V8 yourself** at the exact tag:

       fetch v8
       git checkout <exact-tag>
       gclient sync -D
       gn gen out/release --args='is_debug=false v8_enable_disassembler=true v8_enable_object_print=true v8_enable_pointer_compression=false'
       ninja -C out/release d8

   Build arguments are part of the contract: Node builds with pointer compression **off**, Electron
   with it **on**; a debug build adds fields and pads that break the layout. Match the host that
   produced the `.jsc`, not just the version number.

The patch has to do more than add `loadjsc()`:

- bypass the version, source, flag, and read-only-snapshot identity checks — but keep the payload
  checksum, magic-family check, payload-length bound, and deserializer protocol checks;
- tolerate a magic whose low 16 bits differ, after confirming the family and that the declared
  payload length reaches the file boundary;
- avoid recursive `SharedFunctionInfo` printing. A constant pool that contains a function re-enters
  disassembly; without a visited set or a flat work queue the output stops after a few functions.

Then dump the listing:

    ./d8 -e "loadjsc('sample.jsc')" > sample.txt

Do not reformat the text. View8 and its forks key off markers such as `Start BytecodeArray`,
`End BytecodeArray`, `Start FixedArray`, and `Start SharedFunctionInfo`. A JSON formatter or a
line-wrap pass breaks the parser, not the target.

## Decompile the listing

Use the View8 fork that matches the dump format:

    cd View8
    python view8.py --disassembled ../sample.txt sample.js

Upstream View8 uses the same idea with `-d` / `--path` for the disassembler. `--export-format`
can emit `v8_opcode`, `translated`, or `decompiled`; keep the opcode view when a recovered block
looks wrong, because it shows which instruction the translator failed on.

What the output is and is not:

- **observed:** the d8 listing for the artifact you hashed;
- **inferred:** the JavaScript reconstruction. Identifiers are gone or synthetic, control flow is
  restructured, array/object literals are rebuilt from boilerplate descriptions, and constant
  folding is not reversed;
- a plausible function can be semantically wrong when the opcode map belongs to another V8 tag.
  The usual symptom is one function that decompiles cleanly and computes the wrong constant.

If only a handful of functions appear, suspect recursive printing, an incomplete constant-pool walk,
or a Node-compiled blob that still references its original `snapshot_blob`. The `jsc2js` README
reports that Electron-produced `.jsc` is the reliable case and Node-produced blobs may not
decompile normally.

## Verify before you use it

1. Hash the `.jsc` and the d8 binary; record the version tuple and header layout.
2. Take one function with a known input and a known output from the app or a control capture.
3. Run the recovered function on that input. If it computes the right value, label it `observed`
   for that input; test a second input before calling it the algorithm.
4. If the recovered function computes but the server rejects the value, this is no longer a
   decompilation problem. Continue with `references/signature-analysis.md` and
   `references/controlled-experiments.md`: session, binding, freshness, or transport is the layer.

## Limits and handoffs

- V8 5.1 is the reported lower bound; 5.1–5.8 only work when the host actually emitted Ignition
  bytecode. Treat older files as a native/tooling problem, not a reason to skip the version check.
- `.node` addons and packed executables that embed bytecode in a custom structure need native
  extraction first. This reference starts at the `0xC0DE` blob boundary.
- A patched d8 is an analysis tool, not a deliverable. Ship the recovered algorithm or a client that
  calls the original SDK; do not ship a check-bypassing build. Work on a copy and only analyze an app
  you own or are authorized to test.
- No d8 or View8 run is recorded in this repository. The header facts and version-hash arithmetic are
  measured; the disassembly/decompilation steps are documented from the reference material and are
  `unverified` here.
