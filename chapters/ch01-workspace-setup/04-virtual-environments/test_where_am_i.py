from where_am_i import in_virtual_environment


def test_same_prefix_means_global():
    assert in_virtual_environment("/usr", "/usr") is False


def test_different_prefix_means_venv():
    assert in_virtual_environment("/project/.venv", "/usr") is True
