'use strict';

async function getJson(url, options = {}) {
  const timeout = options.timeout_ms || 15000;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeout);
  try {
    const res = await fetch(url, { ...options, signal: controller.signal });
    const text = await res.text();
    let body;
    try { body = JSON.parse(text); } catch { body = text; }
    return { status: res.status, headers: Object.fromEntries(res.headers), body };
  } finally {
    clearTimeout(timer);
  }
}

module.exports = { getJson };
