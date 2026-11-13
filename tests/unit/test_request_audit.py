import json
import request_audit


def test_single_variable(tmp_path, capsys):
    a = tmp_path / 'a.json'
    b = tmp_path / 'b.json'
    a.write_text(json.dumps({'url': '/x', 'headers': {'a': '1'}, 'sign': 'aaa'}))
    b.write_text(json.dumps({'url': '/x', 'headers': {'a': '1'}, 'sign': 'bbb'}))
    rc = request_audit.main([str(a), str(b), '--allow', 'sign', '--must-change', 'sign'])
    assert rc == 0
    out = capsys.readouterr().out
    assert 'single variable: yes' in out


def test_unexpected_field_fails(tmp_path):
    a = tmp_path / 'a.json'
    b = tmp_path / 'b.json'
    a.write_text(json.dumps({'url': '/x', 'ts': 1}))
    b.write_text(json.dumps({'url': '/x', 'ts': 2}))
    assert request_audit.main([str(a), str(b), '--allow', 'sign']) == 1
