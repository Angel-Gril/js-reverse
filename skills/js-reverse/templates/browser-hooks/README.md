# Browser hooks

Paste `hooks.js` before the code it observes (extension, preload, proxy-injected response).
Console injection is too late for load-time code. Produce deliverable values in a clean profile,
not in the profile that has hooks installed.

Generate a narrower file with:

    python skills/js-reverse/scripts/hookgen.py --type xhr --target /api/login --out hooks.js
