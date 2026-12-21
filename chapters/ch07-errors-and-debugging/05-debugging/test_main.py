from main import cart_total, cart_total_buggy


def test_fixed_total():
    assert cart_total([499.0, 1299.0, 250.0], 10) == 1843.2


def test_buggy_version_only_counts_last_item():
    assert cart_total_buggy([499.0, 1299.0, 250.0], 0) == 250.0
