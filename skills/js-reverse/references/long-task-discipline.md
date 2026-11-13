# Long-task discipline — keeping a long session honest

**What this answers:** how to keep a live record, avoid re-proving the same thing, and notice drift.
**When to load this:** a task will span many runs, versions, or days.

## The live record

Keep one file per task, updated at every checkpoint:

    Goal: <testable sentence>
    SDK: <URL, version, SHA-256>
    Control: <how to reproduce a success>
    Reached: S? (what is proven)
    Route: R? (why)
    Open: <the next question>
    Tried: <attempt, result, classification>
    Invalidates: <what would make the current conclusion wrong>

A checkpoint is not a conclusion. Mark it as a checkpoint and state what remains.

## Single-variable discipline

- Change one thing per run.
- Record the run number, time, and the exact input.
- Keep the control alongside the candidate.
- If two things changed, the result is a combination, not attribution.

## Budget

- Count online requests per batch.
- Stop on a rejection; do not spend the budget on hope.
- Offline comparisons are cheaper than online experiments; do them first.
- A large log is bounded at capture time; record the cap.

## Drift controls

- Re-read the goal sentence at each checkpoint.
- Re-check the SDK hash before resuming after a break.
- Keep failed branches and their evidence; do not delete the path that taught you something.
- Separate "observed", "inferred", and "unverified" in the record.
- If the plan changed, write why; do not silently replace the old plan.

## When to stop

- The deliverable sentence is met at the stated level.
- The remaining work needs a dependency you do not have; record the handoff.
- Two attempts of the same shape failed; re-classify before a third.
- The budget or authorization boundary is reached.

## Restarting later

A fresh session should be able to continue from the record without reading the whole transcript. Include
the exact commands, the artifact hashes, the control, and the open question. A record that only says
"analysis done" is not restartable.
