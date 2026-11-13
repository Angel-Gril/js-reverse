import struct

import js_triage


def test_analyse_detects_library_and_hash(tmp_path):
    p = tmp_path / 'bundle.js'
    p.write_text("var x = CryptoJS.AES.encrypt('a','b'); fetch('/api/login?sign=1');", encoding='utf-8')
    raw, text = js_triage.read_text(str(p))
    row = js_triage.analyse(str(p), text, raw)
    assert row['bytes'] == len(raw)
    assert len(row['sha256']) == 64
    assert row['counts']['CryptoJS'] >= 1
    assert row['counts']['aes'] >= 1
    assert any('/api/login' in u for u in row['samples']['url'])


def test_v8_cached_data_signal(tmp_path):
    payload = b'\x00' * 16
    raw = struct.pack('<6I', 0xC0DE0689, 0x11223344, 1, 2, len(payload), 0) + payload
    p = tmp_path / 'x.jsc'
    p.write_bytes(raw)
    _, text = js_triage.read_text(str(p))
    row = js_triage.analyse(str(p), text, raw)
    assert row['container'] == 'v8-cached-data'
    assert row['counts']['v8_cached_data'] == 1
    assert 'jsc-and-v8-bytecode' in js_triage.next_step(row)


def test_vmp_signal(tmp_path):
    p = tmp_path / 'vm.js'
    p.write_text('var a=[' + ','.join(['1'] * 300) + ']; while(true){switch(a[0]){case 0:break;}}', encoding='utf-8')
    raw, text = js_triage.read_text(str(p))
    row = js_triage.analyse(str(p), text, raw)
    assert row['vmp_score'] >= 3
