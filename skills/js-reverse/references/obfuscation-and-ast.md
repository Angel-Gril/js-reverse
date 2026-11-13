# Obfuscation and AST deobfuscation

**What this answers:** which obfuscation family you are looking at, the order of rewrite passes, and
how to prove a rewrite is safe. **When to load this:** the code is unreadable through structure, not
just minified.

## Three layers, and the rule that keeps them honest

1. **Minification** — short names, removed whitespace, one long line. The logic is intact and a
   formatter or source map is enough.
2. **Obfuscation** — encoded strings, string arrays, control-flow flattening, opaque predicates,
   self-defending wrappers. The logic is intact but written differently.
3. **Virtualization** — the original logic is compiled to bytecode and executed by an interpreter.
   This is `references/jsvmp.md`, not an AST problem.

Do not apply an AST rewrite to layer 3 and call the readable residue the algorithm. Identify the layer
first.

## Detection signals

| Signal | Likely family | First action |
|---|---|---|
| `_0x` names + one large string array | obfuscator.io style | locate the decoder and array |
| string array rotated by an IIFE | string-array rotation | evaluate the bootstrap, not the table by hand |
| `while(true)` + numeric `switch` + large array | JSVMP | switch to `jsvmp.md` |
| `eval(function(p,a,c,k,e,d)` | packer | unpack once, then re-triage |
| `01` or `\x61\x62` everywhere | encoding | decode, then parse |
| `atob`/`charCodeAt` chains everywhere | custom encoder | hook the decoder at runtime |
| every function is a flat `while` + state variable | control-flow flattening | reconstruct the state machine |
| `[]` plus `![]` arithmetic | JSFuck | evaluate or rewrite constants |
| `ﾟωﾟﾉ` / `_$_$_` | AAEncode/JJEncode | decode with the original runtime |

Run `python scripts/deob_scan.py <file>` for a first classification. It reports the signals it sees,
extracts candidate string tables, and writes a report. It intentionally does **not** claim a
deobfuscated result.

## The pass order

A safe batch follows this order. Each pass must re-parse before the next one runs.

1. **Normalize encoding** — decode `\xNN`, `\uNNNN`, and HTML entities in string literals.
2. **Evaluate the bootstrap** — run the string-array rotation/decoder in a sandbox, not by hand.
3. **Inline constant strings** — replace array references with decoded values.
4. **Fold constants** — only when both operands are literals and the operator is side-effect free.
5. **Simplify opaque predicates** — only when the condition is provably constant.
6. **Unflatten control flow** — reconstruct the state variable, then remove the dispatcher.
7. **Rename** — last, after the structure is understood.

Passes before the bootstrap is evaluated will read garbage. Passes after a failed parse are corruption,
not progress.

## Safe-rewrite rules

A node is certainly foldable when:

- all operands are literals (no identifier, call, `this`, or getter);
- the operator has no side effects and no coercion surprise;
- the result is not observed by `toString`/`valueOf` on a custom object;
- the code is not inside a function whose source is checked.

When unsure, leave it and instrument. A readable view that changes behaviour is worse than an
unreadable original.

## String tables and the minimal bootstrap

The usual pattern is:

    var arr = ['ab', 'cd', ...];
    (function (a, n) { /* rotate */ })(arr, 0x12);
    function dec(i) { return arr[i - 0x10]; }

The safe order is: extract the array and the rotation IIFE, run only those in a sandbox, capture the
final array, then replace calls. Do not run the whole file to decode one string.

If the decoder depends on browser APIs, provide the smallest environment that makes it run; record
every stub. A decoder that runs locally but returns a different string is not decoded.

## Rewriting with a real parser

The repository ships detection and ordering, not a JS parser. A real rewrite needs Node plus
`@babel/parser`, `@babel/traverse`, `@babel/generator`, and `@babel/types`. That is one install
away; do not hand-roll a parser for production code.

Minimum loop:

    parse -> traverse/rewrite -> generate -> re-parse -> compare behaviour

Compare the original and rewritten code on the same inputs: the signing function's output, error
behaviour, and side effects. A readable file that produces a different value is a failed rewrite.

## Proving the batch helped

Record before and after:

- byte size and parse status;
- number of string-array references remaining;
- number of dispatcher loops remaining;
- the target function's output on a fixed input;
- any runtime exception.

A batch "helped" only if the output is unchanged and the residue is smaller. If the output changed,
revert and find the pass that broke it.

## Validation levels and counterexamples

A rewrite is judged on four levels, and only the second is success:

1. it parses;
2. it behaves the same on the same inputs;
3. it is simpler (fewer nodes, strings, dispatcher branches);
4. it is readable.

Readability and similarity cannot replace level 2. A candidate that parses but changes behaviour is the
most dangerous outcome; snapshot equality on one fixture is not a proof of semantic equivalence.

| Rewrite | Semantics to preserve |
|---|---|
| constant folding | IEEE-754 doubles, negative zero, NaN/Infinity, string coercion, no truncating decimals for looks |
| call replacement by name | lexical binding; a local `atob` or `parseInt` can shadow the global |
| decoding base64/hex literals | the encoded string may be real business input; prefer an annotated view |
| deleting an always-false branch | `var` hoisting, block scope, and exception timing |
| rewriting member access/calls | `this`, getter side effects and count, evaluation order, optional chaining, exceptions |
| printing a trace | `getter`/`toString` side effects from serializing arguments |

Keep the original, the candidate, their SHA-256 values, and the diff. Use a fixture with explicit time
and random inputs. Change one rule at a time. A candidate that only looks readable is an analysis copy,
not a production signer.

## When to stop rewriting

- The value can be produced by calling the original code: run it rather than read it.
- The code is virtualized: go to `references/jsvmp.md`.
- The server ships a different obfuscation per session: static work has no shelf life; use R4/R5.
- The next pass would require guessing semantics: instrument at runtime instead.
