from utils.sign import sign


def test_order_independent():
    a = sign({'b': 2, 'a': 1, 'ts': 1000}, 'secret')
    b = sign({'a': 1, 'b': 2, 'ts': 1000}, 'secret')
    assert a == b
    assert len(a) == 64


if __name__ == '__main__':
    test_order_independent()
    print('ok')
