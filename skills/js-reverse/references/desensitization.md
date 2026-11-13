# Desensitization — before publishing anything

**What this answers:** what must be removed from notes, scripts, screenshots, and fixtures before they
leave the private workspace. **When to load this:** before a commit, a report, a ticket, or a public
write-up.

## What counts as sensitive

| Item | Why |
|---|---|
| domains, hostnames, IPs, internal paths | identifies the target and its owner |
| cookies, tokens, API keys, authorization headers | grants access |
| account IDs, phone numbers, emails, order IDs | personal data |
| request/response bodies with real user data | private data |
| SDK files or source maps from a non-public target | copyrighted and identifying |
| screenshots with URLs, names, avatars, or console values | visual leak |
| hashes of private files combined with a public name | re-identification |

## Replace, do not merely delete

Deleting a token can leave a request that no longer parses. Replace values with typed placeholders:

    Host: <target-host>
    Cookie: <session-cookie>
    Authorization: Bearer <token>
    sign: <32-hex>
    timestamp: <unix-seconds>

Keep the placeholder's type and length; that is often analytically relevant. Keep the real values only
in a private directory outside the repository.

## Screenshots

- Crop to the relevant code or request; remove browser tabs, URL bars, bookmarks, and account menus.
- Check the console and network panel for tokens before posting.
- Remove avatars and names.
- A blurred token can sometimes be recovered; crop it instead.

## Cases and examples

A reusable case should contain:

- the mechanism and the failure shape;
- the generalized condition;
- the evidence type, not the target's identity;
- a date/version scope.

It should not contain the target's name, endpoint, key, or a request that can be replayed. If the case
cannot be told without the identity, it stays private.

## Repository rules

- `skills/js-reverse/scripts` and `references` contain no target identity.
- Fixtures are synthetic or reduced to a shape-only sample.
- A test that needs a real sample reads it from an untracked private path and skips when absent.
- The leak scan is run before publishing.
- If a secret was committed, rotate it first; deleting the file does not remove it from history.

## What a reader still needs

Desensitization is not vagueness. Keep the SDK hash, the date, the mechanism, the observed behaviour,
and the failure that made the lesson worth writing. Remove the identity, not the evidence.
