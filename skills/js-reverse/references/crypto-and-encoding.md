# Crypto and encoding — identify, extract, reproduce

**What this answers:** what kind of value this is, which parameters the algorithm needs, and how to
reproduce it in Node or Python. **When to load this:** a request or response carries a hash, ciphertext,
signature, or encoded blob.

## Identify by shape first

| Shape | Likely family | Next check |
|---|---|---|
| 32 hex | MD5 | compute MD5 of the candidate plaintext |
| 40 hex | SHA-1 | compute SHA-1 |
| 64 hex | SHA-256 | compute SHA-256 |
| 128 hex | SHA-512 | compute SHA-512 |
| base64, length multiple of 4 | encoding or ciphertext | decode; inspect length and padding |
| base64url (`-_`) | URL-safe encoding | replace `-_` with `+/`, restore padding |
| 16-byte multiple, binary-looking | AES block cipher | find key, IV, mode, padding |
| 8-byte multiple | DES/3DES | find 8-byte key |
| very long decimal/base64 | RSA | find public key and padding |
| length grows with input | stream cipher, XOR, custom encoding | compare fixed prefixes and repeated blocks |
| fixed prefix + random suffix | envelope or signed timestamp | split and analyze the parts |

Run `python scripts/crypto_id.py <value>` for a first pass: it reports encoding, length, entropy,
block alignment, and standard-hash candidates. It cannot prove the algorithm; only a matching
reproduction can.

## Hash and HMAC

Standard families are reproduced directly:

    Node:  crypto.createHash('md5').update(input, 'utf8').digest('hex')
    Node:  crypto.createHmac('sha256', key).update(input).digest('base64')
    Python: hashlib.md5(input.encode()).hexdigest()
    Python: hmac.new(key, input.encode(), hashlib.sha256).hexdigest()

A non-standard result with standard shape usually means one of:

- different input encoding (UTF-8 vs Latin-1 vs UTF-16LE);
- a secret salt or fixed prefix/suffix;
- a different concatenation order;
- a custom implementation (for example `chrsz=16`) that must be extracted as code.

Test with a known input and a known output before building anything. If you do not have a known pair,
generate one by calling the page's function and capture the exact input.

## AES

Record all five parameters before reproducing:

1. key bytes and how they were derived (raw UTF-8, hex, base64, MD5 of a passphrase);
2. IV bytes (or ECB, which has none);
3. mode (CBC, ECB, CTR, CFB, OFB, GCM);
4. padding (PKCS#7, zero, none);
5. output encoding (base64, hex, raw).

CryptoJS defaults are common: CBC, PKCS#7, and a `WordArray` key. `CryptoJS.enc.Utf8.parse` means the
string bytes are the key, not a hash. `CryptoJS.enc.Hex.parse` means the hex string is decoded first.

    Python: AES.new(key, AES.MODE_CBC, iv).encrypt(pad(pt, 16))
    Node:   crypto.createCipheriv('aes-128-cbc', key, iv)

If the ciphertext length is not a block multiple, it is not raw AES with padding; check for a wrapper
or a different encoding.

## DES, 3DES, RC4, XOR

- DES/3DES use 8-byte blocks and 8/16/24-byte keys; check parity and mode.
- RC4 is a stream cipher: the same key stream must be reproduced exactly; a one-byte key difference
  changes everything.
- XOR with a repeating key is self-inverse. Recover the key by XORing known plaintext and ciphertext,
  then verify on a second sample. Base64 after XOR is common.

For all three, reproduce with a second sample before claiming success. A single sample can match by
accident, especially with short keys.

## RSA

Front-end RSA usually means: the server publishes a public key, the page encrypts with PKCS#1 v1.5 or
OAEP, and the result is base64 or hex. It is not reversible without the private key, and that is fine:
to produce a valid value you only need the public key and the same padding.

Find the key:

- a PEM block (`-----BEGIN PUBLIC KEY-----`);
- a base64 DER blob;
- a modulus/exponent pair in a JS object;
- `JSEncrypt`, `forge.pki`, or `SubtleCrypto.importKey`.

| Key form | How it appears | Reproduction |
|---|---|---|
| PEM SPKI | `-----BEGIN PUBLIC KEY-----` | load as SubjectPublicKeyInfo |
| PEM PKCS#1 | `-----BEGIN RSA PUBLIC KEY-----` | load as RSAPublicKey |
| base64 DER | a long base64 blob without headers | decode DER, then load |
| modulus/exponent | decimal/hex fields in a JS object | construct the key from n/e |
| JWK | `{kty:"RSA", n:"...", e:"..."}` | base64url-decode n/e |

For debugging, verify a public/private pair by comparing the modulus; do not assume a pasted key belongs
to the current build.

Record the key format and the padding. Reproduce with `cryptography` (Python) or `node-forge`/Node
`crypto` and compare against one browser-produced ciphertext. RSA output is randomized under PKCS#1
v1.5/OAEP, so byte equality is not expected; decryptability or server acceptance is the check.

## Base64 variants and custom alphabets

Standard base64 uses `A-Za-z0-9+/` with `=` padding. Variants to check:

- base64url: `-_` instead of `+/`, padding often omitted;
- no padding;
- a custom alphabet (a substitution table in the code);
- base64 of a UTF-16 or binary buffer, not a UTF-8 string.

Decode before comparing. A value that looks like base64 but fails to decode may be encrypted binary
that was then hex-encoded, or a custom alphabet.

## Signing patterns

Common constructions, in rough order of frequency:

1. sorted `key=value` pairs joined by `&`, plus a secret;
2. fixed order concatenation, plus a timestamp and secret;
3. JSON string with exact separators (`JSON.stringify` has no spaces by default);
4. path + query + body hash;
5. nonce + timestamp + secret;
6. HMAC over the above, then base64/hex.

The hardest part is usually the **input string**, not the hash. Capture the exact string passed to the
hash function, including case, separators, empty values, URL encoding, and numeric formatting.

## Reproduction rules

- Capture one known input/output pair from the page before writing code.
- Reproduce the exact bytes; do not "clean up" the input.
- Test a second, different input. A single match is a coincidence risk.
- Keep timestamps and nonces generated at send time; never hard-code a captured one.
- If a standard library cannot match, extract the original function rather than approximating it.
- Record the key/IV/salt source and the SDK hash. A key can change with the build.
- Do not put real keys, cookies, or plaintext credentials in the repository.

## When the value is not a standard algorithm

If the shape is stable but no standard construction matches, the implementation may be custom
(modified MD5, a byte-wise mixer, a VM). Move to `references/obfuscation-and-ast.md` or
`references/jsvmp.md`; do not keep guessing parameters against the server.
