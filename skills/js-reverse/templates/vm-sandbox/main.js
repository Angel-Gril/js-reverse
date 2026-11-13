'use strict';

const { load } = require('./utils/sandbox');

const file = process.argv[2];
if (!file) {
  console.error('usage: node main.js <fragment.js>');
  process.exit(2);
}

const sandbox = load(file);
// Replace with the entry the fragment exposes. Do not call every global.
const entry = sandbox.sign || sandbox.getSign || sandbox.encrypt;
if (typeof entry !== 'function') {
  console.error('no signing entry found; enumerate non-built-in globals and adjust');
  process.exit(1);
}
console.log(entry('input'));
