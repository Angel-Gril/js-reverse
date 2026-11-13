# Bundles and webpack

**What this answers:** how to find the signing module inside a bundled app, extract it with its
dependencies, and run it outside the page. **When to load this:** the code contains a module table,
`__webpack_require__`, chunk loaders, or Vite/ESM output.

## Recognise the bundle

| Marker | Build |
|---|---|
| `(function(modules){...})({0:function(...){...}, ...})` | webpack |
| `__webpack_require__`, `__webpack_exports__` | webpack |
| `webpackChunk...` push array | webpack chunk loading |
| `__vite__` / native `import` | Vite/ESM |
| `browserify` wrapper | browserify |
| one huge IIFE with internal `require` map | generic bundler |

Source maps, when present, are much cheaper than extraction. Check for `//# sourceMappingURL=` and fetch
the map before working on the minified file.

## Locate the module

1. Search for the parameter name, error text, or library marker.
2. Note which module function contains the hit (the numeric/string key).
3. Find its `__webpack_require__` dependencies.
4. Confirm the entry: a call at the bottom of the bundle, or an exported object attached to a global.

A hit in a vendor module (CryptoJS, axios) is not the business logic; follow the callers.

## Extract the loader and modules

The practical extraction:

1. copy the bootstrap/loader function (`__webpack_require__` and its cache);
2. copy the target module and every dependency it requires, keeping the original keys;
3. provide the module table shape the loader expects;
4. run it, and add missing dependencies one at a time from the error;
5. at the end, call the exported signing function.

Example shape:

    const modules = {
      1: function (module, exports, __webpack_require__) { /* target */ },
      2: function (module, exports) { /* dependency */ }
    };
    const cache = {};
    function __webpack_require__(id) { /* loader from the bundle */ }
    const target = __webpack_require__(1);
    console.log(target.sign('input'));

Do not rewrite module IDs by hand. Keep the bundle's map and add only what the loader asks for.

## Environment stubs

A bundled browser module may reference `window`, `document`, `navigator`, `location`, or `self`.
Start with:

    global.window = global;
    global.self = global;
    global.document = { cookie: '', createElement: () => ({ style: {} }) };
    global.navigator = { userAgent: '...' };

Then add only what the error proves. This is the same read-difference discipline as
`references/environment-emulation.md`; a bundle does not need a full jsdom.

## Chunk loading

A dynamic import may load a separate chunk at runtime. The signing code may not be in the initial file.

- Capture every script request after the business action.
- Check `webpackChunk` pushes and `__webpack_require__.e` calls.
- Download the chunk, then treat it as another module to extract.
- Record all chunk hashes; a new build can move the signing code to a different chunk.

## Vite/ESM

Vite output uses native modules and often keeps readable chunk names. Use the browser's module graph or
the source map. In Node, dynamic `import()` can load an ESM chunk if its imports resolve; otherwise
extract the function with its helpers.

## Validation

- the extracted function returns the same value as the page for a fixed input;
- a second input also matches;
- the extracted code has no hidden network call (some "sign" functions fetch a config);
- the SDK/chunk hashes are recorded.

If extraction keeps pulling in half the bundle, stop and run the original bundle in a real runtime
(R4) instead. Extraction is a means, not a goal.
