import scan_leaks


def test_exempt_placeholder(tmp_path):
    p = tmp_path / 'doc.md'
    p.write_text('Authorization: Bearer <token>\nhost: example.invalid\n', encoding='utf-8')
    findings = scan_leaks.scan(str(tmp_path), None, 20)
    assert findings == []


def test_detects_private_key(tmp_path):
    p = tmp_path / 'leak.txt'
    p.write_text('-----BEGIN PRIVATE KEY-----\n', encoding='utf-8')
    findings = scan_leaks.scan(str(tmp_path), None, 20)
    assert any(f['category'] == 'private-key' for f in findings)
