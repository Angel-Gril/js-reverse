'use strict';

const assert = require('assert');
const { createSandbox } = require('./utils/sandbox');

const s = createSandbox();
assert.strictEqual(s.window, s);
assert.strictEqual(s.navigator.webdriver, false);
console.log('ok');
