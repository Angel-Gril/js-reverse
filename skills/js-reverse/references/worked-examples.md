# Worked examples, generalized

**What this answers:** three shapes that recur in real work, stripped of site identity. They show the
order of moves, not a recipe to copy. **When to load this:** the symptom index points at a familiar shape
and you want a concrete sequence.

## Example 1 — a response is encrypted, the page shows plaintext

Observed: a JSON field is a base64 blob; the page renders readable rows after load. The browser can read
it, so the key is in the loaded code or in the response.

1. Break on the render path or search the loaded scripts for `decrypt(`, `AES`, `CryptoJS`.
2. Break at the return of the candidate function. If the return is the plaintext object, you have the
   decrypt function.
3. Read the closure scope: the key and IV are often variables declared a few lines above, not arguments.
   Record their exact bytes and whether they are `Utf8.parse`, `Hex.parse`, or a hash.
4. Copy the call shape: mode, padding, output encoding. If the code says ECB but also passes an IV, the
   IV is ignored; do not add it to a CBC reproduction by assumption.
5. Reproduce in Python/Node and compare one captured ciphertext. Then test a second response.
6. If the key changes per session, the key delivery is part of the algorithm; find the bootstrap request.

Common failure: the key looks like a string but is actually a hex constant, or the ciphertext is
base64url and the missing padding changes the first block. Decode first, then compare bytes.

## Example 2 — a signed pagination parameter

Observed: `m` looks like `<hex>|<unix-seconds>`; every page has a different value even for the same
query. The request works only for the page that generated it.

1. Split the value at the separator. Test which part changes with time and which with content.
2. Set an XHR breakpoint on the list endpoint and walk one frame up. The request function usually builds
   the timestamp and the signature next to each other.
3. Record the exact timestamp expression. Obfuscated arithmetic such as
   `Date.parse(new Date()) + (a + b + c)` often folds to milliseconds; the divisor folds to 1000. Verify
   with a fixed clock rather than simplifying by eye.
4. The cipher part may come from a helper that builds a string at runtime and `eval`s it. Hook `eval`
   or `Function` and capture the generated source. A helper that assembles characters with
   `String.fromCharCode` is building a decoder, not the signing algorithm.
5. Extract the helper with its constants, expose one function that takes the timestamp, and compare its
   output with a page value at the same timestamp.
6. In the client, compute the timestamp and signature at send time; never reuse a captured pair.

Common failure: the decimal timestamp is in milliseconds in one place and seconds in another. Reproduce
the exact value passed to the hash, including the separator and case.

## Example 3 — a jQuery form encrypts one field

Observed: a form POST carries a password field that is plaintext in the input and ciphertext on the wire.
The Elements panel shows the click handler as jQuery internals.

1. Do not follow jQuery's wrapper. Hook `$.fn.on` (or the shorthand methods) and expose the real
   callback, or use a userscript that maps element + event to the handler.
2. Trigger the click and follow the handler's stack to the input read and the encryption call.
3. Confirm whether the handler writes the ciphertext back into the input before the native form submit.
   If it does, the request is a normal form POST; the value is produced in the click path.
4. Reproduce the cipher with the key/IV from the handler, then test a second password.
5. If the handler also sets a hidden token or a timestamp, capture all linked fields from one call; do
   not assemble them from different runs.

## Example 4 — a bundle exposes only a module table

Observed: one large webpack bundle, no global signing function, and a search hit inside module 47.

1. Read the loader and the module table; do not rewrite module IDs.
2. Extract module 47 and its `__webpack_require__` dependencies. Add missing modules from the error.
3. Provide only the browser globals the module actually touches; start with `window/self/document`.
4. Call the exported entry with a fixed input and compare with the page.
5. If extraction pulls in half the bundle, run the original bundle in a real runtime (R4) instead.

## Example 5 — an Electron app ships bytecode instead of source

Observed: an Electron app has no readable `app.asar` entries, but individual files still extract. The
entry points load `main.jsc` and `preload.jsc`; one hashed `.jsc` exports a validation function.

1. Extract entries one at a time rather than repairing the whole archive. Record the entry names and
   hashes; the `main.js` loader shows the require chain and which hashed file carries the check.
2. Parse each `.jsc` header and recover the V8 tag with `scripts/jsc_header.py`. Build or fetch d8 for
   that exact tag; a neighbouring tag disassembles into plausible but wrong opcodes.
3. Print the constant pool, not only the instructions. Array literals appear as boilerplate
   descriptions, so the matrix/table of constants must be expanded or it looks absent.
4. Decompile the listing and read the exported surface. A validation function may be a short wrapper
   around a matrix/vector comparison, with the data in sibling exports.
5. Check the runtime for `Proxy` wrappers around those exports. A `get` trap can XOR, subtract, or
   reverse an array on every read, so the decompiled constants are **pre-trap**, not the values the
   check actually compares. Reproduce the trap before solving or calling the function.
6. Verify the solved input through the original check, then through the target's business response.
   A matrix that inverts is a result only if the target accepts the resulting value.

Common failure: treating the decompiled constant arrays as ground truth while the loader mutates them
at property access. The static listing is `observed`; the effective runtime values are a separate
measurement.

## What all five have in common

- The value is located from the request inward, not by reading the whole file.
- The exact input string/bytes are captured before the algorithm is reproduced.
- One captured sample is never enough; a second input is the minimum check.
- The final proof is the target's business response, not a matching string.
