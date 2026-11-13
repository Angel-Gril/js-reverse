# Delivery — turning a working method into a program

**What this answers:** how to choose the delivery route, what a runnable template contains, and what to
verify before calling it done. **When to load this:** the value is understood and something has to run
outside the debugger.

## Choose the lowest route that reaches S3

| Route | Deliverable | Verify |
|---|---|---|
| R0 omit | normal request without the field | S3 on the target endpoint |
| R1 algorithm | Node/Python function | fixed input matches; fresh input reaches S3 |
| R2 fragment | extracted JS in `vm`/`execjs` | same as R1, with the fragment's dependencies |
| R3 emulation | SDK plus environment patch | fresh value reaches S3 |
| R4 real runtime | original SDK in a browser engine | S3 plus a stated browser dependency |
| R5 page value | browser produces, local sends | unused value reaches S3 |
| R6 in-page | browser sends | S3 with a full browser dependency |

Do not present R4–R6 as browser-free. The deliverable description must name who supplies the session
and who renews it.

## Templates

`skills/js-reverse/templates/node-request/` — Node client with a sign callback, retry policy, and a
test that checks the signing output independently of the network.

`skills/js-reverse/templates/python-request/` — standard-library client plus optional
`requests`/`pycryptodome`; the same interface, for environments where Node is unavailable.

`skills/js-reverse/templates/vm-sandbox/` — load an extracted fragment in a Node `vm` with a minimal
environment and export the signing entry.

`skills/js-reverse/templates/browser-hooks/` — paste-ready observation hooks; not a delivery runtime.

Each template has a `README` or header explaining what to replace. The template is a starting point,
not a site adapter.

## Invariants for any client

- compute dynamic fields at send time, never at import time;
- one session object, explicit cookie handling, no hidden global state;
- a bounded timeout, and a retry policy only for idempotent methods;
- structured output (JSONL or JSON) with stable field names;
- a checkpoint/cursor for pagination, with a stop condition for empty pages and repeated cursors;
- a dry-run mode that builds the request without sending it;
- no secrets in source; read them from config or environment;
- logs redact cookies, tokens, and signed values.

## Validation

Offline:

- known input -> known output for the signing function;
- a second input to avoid coincidence;
- template unit test that does not require the target;
- syntax/import check on the delivered entry point.

Online:

- fresh input, not a replayed sample;
- reach S3 and assert the business field;
- run at least the number of times the user/project requires (default: 5 representative requests);
- test the failure path: expired session, empty page, business error;
- record the exact commands and the counts.

A unit test passing is not an online validation. An online single success is not sustainability.

## Pagination and recovery

- Follow the API's own cursor/has_more contract, not a guessed page count.
- Treat an empty intermediate page as a possible contract behavior, not automatically the end.
- Persist a checkpoint after a confirmed page; on restart, verify the cursor still belongs to the same
  session/order.
- Deduplicate by the target's stable ID.
- Do not retry a non-idempotent POST unless the API documents idempotency.

## Collection and recovery

When the deliverable is a collector rather than one request:

- **Items path** — a JSON dot path such as `data.items`; an empty path means the top-level array.
- **Success contract** — assert the business code/field. HTTP 200 is not collection success.
- **Item key** — deduplicate by a stable ID across pages and resume.
- **Pagination** — `page`, `offset`, `cursor`, or none. A cursor of numeric 0 is valid; only null/empty
  ends a cursor unless an explicit `has_more` field says otherwise.
- **Page cap** — a total limit, with `limited` as a result rather than an infinite loop.
- **Empty intermediate page** — do not treat it as the end when the API has an explicit end field.
- **Repeated cursor** — reject it by default; allow a bounded retry only when the API contract says so.
- **Retries** — only for idempotent methods (GET/HEAD/OPTIONS) unless idempotency is documented.
- **Resume** — write each validated page to JSONL, flush, then atomically update a checkpoint holding
  the job key, output path, committed-prefix hash, and next cursor. A crash may re-request the last
  uncommitted page; the callback must be a read or idempotent.
- **Job key** — change it when query/endpoint/sign logic changes; do not mix accounts or data scopes in
  one output.
- **Lock** — one writer per output. Do not steal a stale lock without confirming the old process died.

Validate the signing path independently from the collector: a known input/output pair, a second input,
and a run of the collector with the signer replaced by a fixture. A passing collector on synthetic data
does not prove the live endpoint.

## What to hand over

- the runnable program and its entry command;
- a config example with placeholders, no real secrets;
- a sample of the output with sensitive fields removed;
- the verification record: commands, counts, levels reached;
- known limitations and the conditions that invalidate the result;
- the SDK hash and date, so a future regression starts from the right baseline.

If the deliverable depends on a browser, say which browser, which version, and which session source. If
it depends on a value the page generates, say that the page must stay open or be relaunched.

## Failure handling in the program

- distinguish `not_sent`, `transport_error`, `rejected`, `accepted`, `target_ok`;
- stop the batch on rejection; do not hammer;
- expose a single structured error with the business code and request ID;
- never fabricate a successful response or a signature when the route fails.
