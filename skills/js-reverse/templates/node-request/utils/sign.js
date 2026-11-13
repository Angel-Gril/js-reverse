'use strict';

// Replace this with the reproduction you verified. Keep dynamic fields
// (timestamp, nonce) generated at call time, never at module load.
const crypto = require('crypto');

function sign(params, secret) {
  const canonical = Object.keys(params)
    .filter((k) => params[k] !== undefined && params[k] !== null)
    .sort()
    .map((k) => k + '=' + params[k])
    .join('&');
  return crypto.createHmac('sha256', secret).update(canonical).digest('hex');
}

module.exports = { sign };
