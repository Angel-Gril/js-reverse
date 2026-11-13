import json
import fold


def test_jsonl_summary(tmp_path):
    p = tmp_path / 't.jsonl'
    p.write_text('\n'.join(json.dumps({'sign': 'a' if i < 2 else 'b'}) for i in range(4)))
    rc = fold.main([str(p), '--key', 'sign', '--json'])
    assert rc == 0
