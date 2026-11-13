import hashlib
import crypto_id


def test_md5_match():
    value = hashlib.md5(b'123456').hexdigest()
    info = crypto_id.classify(value)
    assert info['encoding'] == 'hex'
    assert 'md5-like' in info['family']
    cands = crypto_id.candidates('123456')
    assert cands['md5'] == value


def test_base64_family():
    info = crypto_id.classify('QUJDREVGR0hJSktMTU5PUA==')
    assert info['encoding'] == 'base64'
    assert info['raw_bytes'] == 16
    assert info['block_alignment']['16'] is True
