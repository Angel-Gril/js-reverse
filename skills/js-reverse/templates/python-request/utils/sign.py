"""Signing adapter. Replace with the verified reproduction."""
import hashlib
import hmac


def sign(params, secret):
    canonical = '&'.join(
        '%s=%s' % (k, params[k])
        for k in sorted(params)
        if params[k] is not None
    )
    return hmac.new(secret.encode(), canonical.encode(), hashlib.sha256).hexdigest()
