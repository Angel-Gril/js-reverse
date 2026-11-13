import base64
import token_inspect


def test_envelope(tmp_path):
    samples = tmp_path / 's.txt'
    base = bytes.fromhex('deadbeef')
    lines = [base64.b64encode(base + bytes([i, i + 1])).decode() for i in range(4)]
    samples.write_text('\n'.join(lines))
    rc = token_inspect.main([str(samples), '--json'])
    assert rc == 0
