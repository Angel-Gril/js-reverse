'use strict';

const assert = require('assert');
const { sign } = require('./utils/sign');

const a = sign({ b: 2, a: 1, ts: 1000 }, 'secret');
const b = sign({ a: 1, b: 2, ts: 1000 }, 'secret');
assert.strictEqual(a, b, 'key order must not change the signature');
assert.match(a, /^[0-9a-f]{64}$/);
console.log('ok', a);
