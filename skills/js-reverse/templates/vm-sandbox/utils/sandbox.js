'use strict';

const vm = require('vm');
const fs = require('fs');

function createSandbox(extra = {}) {
  const sandbox = {
    console,
    setTimeout, clearTimeout, setInterval, clearInterval,
    TextEncoder, TextDecoder,
    navigator: {
      userAgent: 'Mozilla/5.0',
      language: 'en-US',
      languages: ['en-US', 'en'],
      platform: 'Linux x86_64',
      hardwareConcurrency: 8,
      webdriver: false,
    },
    location: { href: 'https://example.invalid/', hostname: 'example.invalid' },
    screen: { width: 1920, height: 1080, colorDepth: 24 },
    document: { cookie: '', createElement: () => ({ style: {} }) },
    ...extra,
  };
  sandbox.window = sandbox;
  sandbox.self = sandbox;
  sandbox.globalThis = sandbox;
  sandbox.top = sandbox;
  sandbox.parent = sandbox;
  return sandbox;
}

function load(file, extra = {}, timeout = 5000) {
  const code = fs.readFileSync(file, 'utf8');
  const sandbox = createSandbox(extra);
  vm.createContext(sandbox);
  vm.runInContext(code, sandbox, { timeout, filename: file });
  return sandbox;
}

module.exports = { createSandbox, load };
