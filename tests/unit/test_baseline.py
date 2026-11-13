import baseline


def test_create_check_and_change(tmp_path):
    f = tmp_path / 'sdk.js'
    f.write_text('var a=1;', encoding='utf-8')
    assert baseline.main(['create', '--root', str(tmp_path), '--files', 'sdk.js',
                          '--manifest', 'base.json', '--identity', 'version=1']) == 0
    assert baseline.main(['check', '--root', str(tmp_path), '--manifest', 'base.json']) == 0
    f.write_text('var a=2;', encoding='utf-8')
    assert baseline.main(['check', '--root', str(tmp_path), '--manifest', 'base.json']) == 1
