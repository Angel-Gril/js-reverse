import deob_scan


def test_string_array_detected(tmp_path):
    p = tmp_path / 'o.js'
    p.write_text("var _0xabc = ['bG9hZGluZw==','ZmxhZ3tqc19yZXY=','aXNfZnVu','eA=='];" * 2, encoding='utf-8')
    raw, text = deob_scan.read(str(p))
    rows = deob_scan.find_arrays(text)
    assert rows
    assert rows[0]['count'] >= 4
