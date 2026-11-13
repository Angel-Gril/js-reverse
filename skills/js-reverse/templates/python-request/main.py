"""Runnable entry point. Replace the target and the success assertion."""
import json
import os
import time
from urllib.parse import urlencode

from utils.request import get_json
from utils.sign import sign


def run():
    base = os.environ.get('TARGET_BASE', 'https://example.invalid')
    secret = os.environ.get('SIGN_SECRET', 'replace-me')
    params = {'page': 1, 'ts': int(time.time())}
    params['sign'] = sign(params, secret)
    url = base.rstrip('/') + '/api/items?' + urlencode(params)
    out = get_json(url)
    # Assert the business field here, not just the status.
    print(json.dumps({'status': out['status'], 'body': out['body']}, ensure_ascii=False, indent=2))
    return out


if __name__ == '__main__':
    run()
