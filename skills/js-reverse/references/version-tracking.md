# Version tracking — keeping a conclusion usable

**What this answers:** which identity belongs to what, how to record a conclusion so a later session can
trust it, and how to regress after the SDK changes. **When to load this:** the target is long-lived,
the SDK updates, or you inherit a previous analysis.

## Six identities that are not interchangeable

| Identity | Source | Use |
|---|---|---|
| SDK file and SHA-256 | the resource the page actually loads | the only reliable code identity |
| public version string | inside the source | the directory name |
| request-header version | the outgoing request | describes that header only |
| protocol marker | magic bytes in a token | tells whether the envelope changed |
| runtime version | dependency lockfile | reproduces the environment |
| implementation revision | your code's commit/tag | separates your changes from SDK changes |

If the version is unknown, write `unconfirmed`. Do not infer it from a CDN path, a header, or a default
value in the code. Those are different facts.

## Directory shape

    <target>/
      README.md                 route, endpoints, success criteria, verification boundary
      change-log.md             version differences and re-location notes
      <sdk-version>/
        README.md               source, hash, entry, I/O, experiments, evidence, limits

The entry page answers: what this endpoint does, which route is current, what success looks like, and
how far it was verified. The version page records the source URL, full hash, module entry, inputs and
outputs, the location process, experiment results, and limitations.

## How to write a conclusion

    Conclusion: <one sentence>
    Scope: <endpoint> / <SDK version and hash> / <observation date> / <account or session state>
    Level: S?; Strength: observed / supported / excluded / proven
    Basis: source report / static reading / runtime observation / local equivalence / server acceptance
    Unverified: <multi-target, continuity, renewal, next day>
    Invalidates when: <what change forces re-verification>

Strength describes how good the control was. Basis describes where the evidence came from. They are
different axes and must not be collapsed into one "verified" label.

## The fixed iteration

| Step | Do | Criterion |
|---|---|---|
| capture | take samples and a control | sample complete, control reaches S3 |
| analyze | decode and compare | structure matches or difference recorded |
| generate | produce a candidate | passes offline shape checks |
| validate | bounded online test | reaches the target level or is classified |
| log | write the conclusion and archive evidence | one fact in one place, links elsewhere |

## Regression after an SDK change

1. Save the new SDK and its hash; compare the URL and protocol marker.
2. Restore a successful control, then try the local candidate.
3. Use a fresh snapshot and request; do not fill missing fields with empty values.
4. Offline equality only proves local compatibility. Re-assert the business fields online.
5. Keep the last successful batch; create a new batch for the new version.

Old internal findings do not automatically carry over. Say which are inherited assumptions and which
were re-verified.

## When a conclusion was wrong

Do not rewrite the original evidence. Add a dated correction at the conclusion:

- what the old claim was;
- which evidence overturned it;
- the current strength;
- which other conclusions are unaffected.

The last item is mandatory; without it a reader may discard still-valid positive results.

## Date and scope discipline

- Write the observation date, not the archive date.
- Write the endpoint, not "the site". Different endpoints on one site can have different gates.
- A server policy can change while the SDK hash stays the same. Hash equality is not behaviour
  equality.
- "Optional" and "replayable" are dated observations, not permanent properties.
