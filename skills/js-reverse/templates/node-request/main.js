'use strict';

const { sign } = require('./utils/sign');
const { getJson } = require('./utils/request');

const BASE = process.env.TARGET_BASE || 'https://example.invalid';
const SECRET = process.env.SIGN_SECRET || 'replace-me';

async function run() {
  const params = { page: 1, ts: Math.floor(Date.now() / 1000) };
  const signature = sign(params, SECRET);
  const url = new URL('/api/items', BASE);
  Object.entries({ ...params, sign: signature }).forEach(([k, v]) => url.searchParams.set(k, v));

  const out = await getJson(url.toString(), { timeout_ms: 15000 });
  // Assert the business field, not the status code. Replace this check.
  console.log(JSON.stringify({ status: out.status, body: out.body }, null, 2));
  return out;
}

if (require.main === module) {
  run().catch((err) => { console.error(err); process.exit(1); });
}

module.exports = { run };
