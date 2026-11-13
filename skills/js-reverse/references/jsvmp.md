# JSVMP — reading a private instruction stream

**What this answers:** how to recognise a JS virtual machine, how deep to go, how to read a stack or
register interpreter, and how to prove a rebuilt executor still preserves semantics.
**When to load this:** one entry call receives a huge literal plus a dependency array, and a dispatcher
loop sits behind it.

## Why this shape changes the plan

jsvmp compiles the original logic to a private opcode stream and ships an interpreter to execute it.
Unlike a native VM, the interpreter is JavaScript you can read, run, instrument, and re-run in a REPL.
That is the advantage: a wrong hypothesis is one probe away from a correction.

Two facts drive the work:

- **The literal is the program.** Every character (stack machine) or decoded integer (register machine)
  is an opcode or operand. Its length is a lower bound on program size, and its encoding names the
  loader you must undo first.
- **The dependency array is an import table and an environment probe.** A typical entry passes
  `[Object, Math, setTimeout, ..., void 0 !== x ? x : void 0, false, entryFn, arg]`. The VM reads its
  globals through this array, and the `typeof`/`void 0` guards double as a fingerprint check. Hostile
  or missing values here are how a harness gets detected.

The vendor chose a JS-layer VM rather than WASM for a reason: it needs direct access to JS objects and
the browser environment. Expect fingerprint collection (canvas, screen, fonts, storage) woven into the
guest program, not only crypto.

## Recognition

| Signal | What it looks like | Confidence |
|---|---|---|
| Entry shape | one call with a huge string literal and a globals array | near-certain with the next two |
| Interpreter shape | a `while`/`for` containing a large `switch` or if-chain, usually the deepest indentation in the file | strong |
| Opcode fetch | `parseInt(s[i] + s[i+1], 16); i += 2`, or `opcode[++PC]` cascades inside each case | strong |
| State | `stack[++sp] = v` / `v = stack[sp--]` (stack) or `h[opcode[++PC]] = ...` (register file) | decides stack vs register |
| Loader | base64 charset ops, 7-bit continuation (varint), or ZigZag `(A >> 1) ^ -(1 & A)` | program is encoded, not encrypted |

A large `switch` alone proves nothing: a parser or a state machine looks the same. The loop must
**read a cursor from a data buffer, dispatch on the value, and write the cursor back**. A readable
interpreter does not mean you must read it — try the call-first route below.

Wire parameter names are a recognition hint, never proof. Do not route on a name; confirm the entry,
the cursor, and the state idiom. Names also change between builds.

## The cheaper question first: call it

The order that most often avoids VM analysis entirely:

1. **AST pre-deobfuscation.** Restore string arrays, fold self-executing wrappers, propagate constants.
   This can halve a sample and makes later steps debuggable in an IDE. Use
   `references/obfuscation-and-ast.md` and `scripts/deob_scan.py`; do not attempt VM reading inside an
   un-restored browser view.
2. **Fill the environment.** Provide the `window`/`document`/`navigator`/canvas surface the script
   probes. Canvas fingerprints are hardware-linked; a synthetic value may work today and be rejected
   later. Each patch is a variable, not a fact. See `references/environment-emulation.md`.
3. **Export the target function and call it.** This frequently produces the needed value before any VM
   reading. A harness that calls the guest is a legitimate deliverable (G1 form three).

Read the VM only when you must understand or alter the algorithm, or when the environment it demands is
more expensive to fake than the VM is to read.

## How deep: the A/B/C ladder

| Level | What you recover | You are here when | You leave when |
|---|---|---|---|
| **A — call the guest** | the harness plus the opcodes that touch the target field | the write-back boundary is known and a few opcodes explain the field | usually never; the harness is the deliverable |
| **B — dispatcher + state carriers** | dispatcher loop, stack/register/context carriers, opcode families with state flow | a critical opcode cannot be interpreted without dispatcher semantics, or a key branch depends on carrier flow | a named downstream need requires re-execution |
| **C — minimal re-interpreter** | the smallest verifiable re-execution of the needed path | multiple paths must be replayed, or batch/protocol rebuild needs an executable fragment | — |

Hard rules: start at A; never jump to C for aesthetics; A→B needs a proven dependency, not a
suspicion; B→C needs a named replay/batch/protocol need. Write the stop decision in four lines:
reuse mode / known inputs / known outputs / still-dependent state carriers.

## Locate the interpreter and clear the porch

- **Find the entry by the literal, not by names.** Search for the huge constant being passed; follow the
  call stack one frame to the VM entry.
- **Copy it into a new file and use an IDE outline.** The entry usually decomposes into a handful of
  closures; outline and reference views tell you which are dead.
- **Simplify guard closures before the interpreter.** Anti-hook scaffolding often looks like logic:
  a `Reflect.construct` probe with bind/prototype fallbacks, or an iterable-to-array spread helper
  throwing `TypeError("Invalid attempt to spread non-iterable instance")`. After checking references,
  replace them with the direct builtin.
- **Do not delete "fake" branches on aesthetics.** A suspicious dual-`if` may fire rarely. Instrument
  its condition variables; a deleted live branch fails silently pages later.

## Source-level tap

When the VM is self-contained and hooks at the API level see nothing, rewrite the script before it runs
and tap the interpreter's own reads and calls.

1. Install the rewrite at the HTTP/proxy layer or local override, scoped to the VM script URL.
2. Prefer an AST tap; a regex tap is a conservative subset and must re-parse before use.
3. Reload so the tap exists before the VM captures its references.
4. Trigger one business action, then read the bounded log; do not read raw thousands of lines.
5. Look at three summaries: hot keys (environment properties), hot methods (`ObjectType.method`), and hot
   functions. These tell you what the VM actually touches.
6. Compare two stage taps when the dispatch is flattened: the first state divergence is the useful
   result, not the full sequence.
7. Remove the tap and reload before producing a clean value.

Failure modes:

| Symptom | Meaning | Next |
|---|---|---|
| `files_rewritten = 0` | URL pattern or content type did not match | verify the script URL and loader path |
| `parse_error` | the tap grammar cannot parse this syntax | fall back to a smaller tap or a real parser |
| page crashes after rewrite | the tap changed semantics | restore the original, compare outputs, narrow the tap |
| hot keys missing | the VM did not read them, or the tap missed the access | instrument the prototype or use a runtime trace |
| log hits the cap | the tap is too broad | filter by name/value fragment and re-run once |

A rewrite is not a result. Check that the rewritten script parses, that the runtime marker fired, and
that the output is unchanged before trusting any log.

## Log analysis

If the log is bounded, analyze it backwards:

1. Search for the final value's prefix; find the call whose return equals it.
2. Read that call's arguments; they are the input to the last step.
3. Repeat until a leaf: user input, time, random, constant, or storage.
4. Compare two requests: fields that never change are constants/keys; fields that change with time or
   content are inputs.
5. Filter by time window (immediately before send), string length, and value fragment. Ignore numeric
   scheduling noise until a string operation appears.
6. Record the call sequence and the first divergence from a known-good run.

Do not infer the algorithm from one trace. A trace shows one path; a second input is the minimum
falsification.

## Stack-machine reading

Operands live on an explicit stack; instructions pop and push. Recognition: `stack[++sp] = v` and
`v = stack[sp--]`, with binary results written back in place. Rename first:

| Original idiom | Rename to |
|---|---|
| `_0xcc6308 = []` | `stack` |
| `_0x2e1055 = 0` | `stackPointer` |
| the fetch index, initialised from an argument | `PC` (start index) and `endIndex` |
| `parseInt(s[i]+s[i+1],16)` | `operationCode` (0x00..0xFF by construction) |
| first popped operand in binary cases | `operandReg`; longer cases `regA`, `regB` |
| the pushed `this`/global at call boundaries | `context` |

The dispatch value may be **computed**, not read directly, for example
`dispatch = 3 & ((13 * operationCode) % 241)`. Derive ranges from the arithmetic, not from a blog's
claim that the loop variable is 0..255. That is the byte range, not the dispatch sequence.

After renaming, rewrite the if-chain dispatch into a real `switch` with an AST. The case bodies are the
instruction semantics; the set of cases is the ISA.

## Register-machine reading

The newer shape has no operand stack. Each case fetches its own operands inline:
`case 3: h[opcode[++PC]] = opcode[++PC];` is `MOV reg, imm`, and `h` is the register/context file.
Verify by instrumenting: log `h`'s indices at one binary op; fixed operand/operand/result indices prove
register addressing.

### Undo the loader before semantics

The program arrives encoded. A common chain, each stage recognisable by its fingerprint:

1. **base64** → unsigned bytes (strip `=`, map chars, recombine bits);
2. **varint** — `o |= (b & 0x7F) << shift; shift += 7` while the high bit continues;
3. **ZigZag** — `(n >> 1) ^ -(n & 1)` maps unsigned back to signed.

A flattened loader loop often reads as four `if`s each ending in `continue`; treat every later block as
the `else` of the earlier one and it reduces to those three stages.
`python scripts/jsvmp_loader_decode.py --selftest` proves the round trip; run it on the literal and
inspect the integer range before reading any case.

### Expect twins

A sample may carry two executors selected by a condition that constant-folds to one side, but the twins
can call each other. Diff them; a patch that "had no effect" may have edited the dead twin. Strict and
sloppy mode differ in `this` handling, which is often why both exist.

## Instruction extraction

Extract mechanically with an AST, not by hand:

1. Pull each case body into its own function (drop the `break`), naming it `op_<code>`.
2. **Type every operand as used.** An operand read as `h[...]` is a register (`R0`, `R1`, …); an operand
   consumed directly is an immediate, and an immediate is a constant by construction because it came
   from the program text.
3. Record operand count per opcode, and let the loader fetch exactly that many before dispatch.
   Data-dependent varargs stay unparameterised until understood.
4. Name what you understand (`MOV`, `ADD`, `JMP`, `STOSB`, …), reuse names for width variants, and call
   the rest `unknown_<code>` rather than guessing.
5. Watch semantic disguises: `h[r] = h[r] - 0` is `ToNumber`, not arithmetic. Name intent, not syntax.
6. One opcode may have two operand widths (for example a conditional jump reads one operand when true,
   two when false). Encode that, or the disassembler desynchronises from that instruction onward.

## Four JS-language traps

Rewriting cases into clean functions breaks in ways native VM work never meets:

1. **Evaluation is strictly left-to-right.** In
   `h[opcode[++PC]][h[opcode[++PC]]] = h[opcode[++PC]]`, the object index is `args[0]`, the member
   index `args[1]`, the RHS `args[2]` — not the Python-like RHS-first order. Verify with side-effect
   logging.
2. **`PC += opcode[++PC]` is not `arg = opcode[++PC]; PC += arg`.** Compound assignment reads the
   left-hand value before evaluating the right. For any PC-accumulating instruction, keep the original
   expression verbatim or compensate by hand; an off-by-one jump executes the wrong opcode and dies
   silently pages later.
3. **`this` pollution.** Calling an extracted op with the caller's `this` leaks `undefined` (strict) or
   `globalThis` (sloppy) into the VM environment. Call with `opFn.apply(undefined, args)` or spread.
4. **`RET` may legitimately return `undefined`.** An executor's `if (result !== undefined) return result;`
   therefore never exits. Branch on the opcode, not the value.

The acceptance test is to run the **real captured program end to end** (a real sample can be hundreds of
thousands of guest instructions) and compare outputs. A clean exit after the fixes is the only proof the
extraction preserved semantics.

## Disassembly, folding, control flow

With a loader and an ISA table you have a static disassembler. Keep each stage as a file:
`program.b64` → `program.bin` → `program.asm` → `program.ir`; every stage is diffable and re-runnable.

- **Fold constant-building idioms with pattern matching, not by reading.** `SETEMP [r]` followed by a run
  of `STOSB [r, imm]` and a member store is a string declaration:
  `locals[r] = String.fromCharCode(imm, imm, …)`. A single `STOSB` idiom can be a third of the program.
  Emit extended pseudo-instructions for folded idioms rather than expanding them by hand.
- **Control flow falls out of compare-and-branch pairs.** `EQ` + `JNZ` with two targets is `if/else`;
  `LT` + `JNZ` back-edge is `while`; a member get + compare + `JNZ` is a `for`.
- **Know what the disassembly does not give you.** Register roles may still be `locals[n]`, constants
  may not be folded, and there may be no re-assembler. State which of these applies before calling the
  output source.

## Reproduction choices

1. **Call the guest** — extract the entry and run it with the original environment (A).
2. **Pure algorithm** — the VM calls a standard primitive and the input string is recoverable.
3. **Whole VM in Node** — load the original file with a minimal environment and call the entry.
4. **Environment emulation** — the VM reads enough browser state that Node patching does not converge.
5. **Real runtime / page-generated value** — the VM is bound to a real engine.

Choose the lowest step that reaches S3. Each step up costs more and proves less independence.

## Checklist

- [ ] entry recognised by the literal plus dependency-array shape, not by a big `switch` alone;
- [ ] call-first order done: AST restore, environment fill, call the entry;
- [ ] A/B/C stop depth stated with its evidence, and the reuse boundary written in four lines;
- [ ] environment patches labelled (each can fail server-side later, canvas especially);
- [ ] guard closures simplified with reference-checked replacements; "dead" branches probed, not cut;
- [ ] stack vs register decided by the state idiom, then the naming map applied;
- [ ] loader undone before semantics; range claims derived from arithmetic, not prose;
- [ ] twins diffed, and patches proven against the live twin by running;
- [ ] operand typing (register/immediate) recorded per opcode; unknown opcodes named `unknown_<code>`;
- [ ] the four JS traps checked in any rebuilt executor;
- [ ] the real program run end to end as the acceptance test;
- [ ] labels: absorbed procedures `inferred`, shipped decoder `observed` (round trip only).
