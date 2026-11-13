import json
import envdiff


def test_missing_and_changed(tmp_path, capsys):
    b = tmp_path / 'browser.json'
    local = tmp_path / 'local.json'
    b.write_text(json.dumps({'navigator': {'userAgent': 'A', 'webdriver': False}}))
    local.write_text(json.dumps({'navigator': {'userAgent': 'B'}}))
    rc = envdiff.main([str(b), str(local)])
    assert rc == 0
    out = capsys.readouterr().out
    assert 'userAgent' in out
    assert 'webdriver' in out
