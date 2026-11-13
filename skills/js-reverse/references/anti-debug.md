# Anti-debugging and observation resistance

**What this answers:** which detection fired, how to confirm it, and how to observe without turning a
working page into a broken one. **When to load this:** an infinite `debugger`, a redirect when DevTools
opens, behaviour that changes under a hook, or a challenge page before the business page.

## Identify the mechanism before bypassing it

Anti-debug is not one thing. Record the symptom and the evidence:

| Symptom | Likely mechanism | First check |
|---|---|---|
| pauses forever on a `debugger` statement | timer/function loop, or `Function("debugger")` | pause on the statement once; inspect the caller |
| page redirects or blanks when DevTools opens | window-size, console timing, or `toString` probe | resize the window and repeat; log console calls |
| only the first request is normal | load-time integrity check | compare original and instrumented runs |
| behaviour changes after a hook | `toString`/property descriptor/native check | restore and re-run with a read-only observer |
| page dies after a fixed delay | timer-based self-check | record time-to-death before changing anything |

## Common mechanisms

### `debugger` loops

- `setInterval(() => { debugger }, 100)`
- a self-calling function containing `debugger`
- `new Function("debugger")` stored and called later

Bypass by filtering the statement at construction time, or by disabling the timer, but record that you
modified the page. Prefer the DevTools "Deactivate breakpoints" toggle for a first look; it does not
change the target's own code.

### DevTools detection

- `window.outerHeight - window.innerHeight > threshold`
- console timing (`console.log` is slow when DevTools is open)
- an object whose `toString` is called only by the console
- `Object.defineProperty` traps that count reads

A bypass that freezes dimensions or silences the console changes the environment. If the value is
fingerprinted, the bypass can make the value rejected. Prefer a separate observation browser and a
clean value-production browser.

### Timing and integrity

- comparing `Date.now()` before and after a block
- checking `Function.prototype.toString` for formatting or wrapper traces
- comparing source length, hashes, or a stored copy
- checking that a native method still has its native form

Do not patch the function being checked. Use an observer that does not modify it, or accept that the
run is instrumented and label its output accordingly.

### Environment and automation checks

Common checks include `navigator.webdriver`, empty plugins, missing `window.chrome`, Selenium/Phantom
globals, headless user agent, and canvas/WebGL/audio fingerprint mismatches. These belong to
`references/environment-emulation.md`; the decision here is whether the check is the reason for the
failure, not how to fake every value.

### Redirect-on-detection

A page may navigate to a harmless page when it detects DevTools. Break on `window.onbeforeunload` or
the `location` setter, then walk one frame up to the detection logic. This locates the check; it does
not make the page safe to instrument.

## Observation that survives

1. **First run without hooks.** Record the normal request and response. This is the control.
2. **Use a separate browser/profile** for instrumented runs. Never produce a deliverable value from a
   contaminated profile.
3. **Prefer non-invasive observation**: network capture, response bodies, a proxy, or a read-only
   wrapper that preserves the descriptor.
4. **Compare original and observed**: request shape, value, body length, timing, exceptions, and call
   order. If anything differs, the observation interfered.
5. **Remove the hook and reload** before the next clean run. If the page persists state, use a fresh
   profile.

## What not to conclude

- A timeout under observation is not proof of detection.
- A clean log is not proof that the code did not run.
- A bypass that makes the page work is not proof that the bypass is safe for the deliverable.
- A detected hook is not a dead end; it is a constraint on how you may observe.

If the target is hardened to the point where non-invasive observation is impossible, the honest route
is R4/R5 (run the original in a real engine, or let the page produce the value), not an ever-deeper
patch pile.
