"""Bounded HTTP helpers using the standard library."""
import json
import urllib.error
import urllib.request


def get_json(url, headers=None, timeout=15):
    req = urllib.request.Request(url, headers=headers or {}, method='GET')
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            text = raw.decode('utf-8', errors='replace')
            try:
                body = json.loads(text)
            except ValueError:
                body = text
            return {'status': resp.status, 'headers': dict(resp.headers), 'body': body}
    except urllib.error.HTTPError as exc:
        return {'status': exc.code, 'headers': dict(exc.headers or {}),
                'body': exc.read().decode('utf-8', errors='replace')}
