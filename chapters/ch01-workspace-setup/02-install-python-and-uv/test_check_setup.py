from check_setup import find_uv, python_is_new_enough


def test_old_python_is_rejected():
    assert python_is_new_enough((3, 12)) is False


def test_book_versions_are_accepted():
    assert python_is_new_enough((3, 14)) is True
    assert python_is_new_enough((3, 15, 3)) is True


def test_find_uv_returns_path_or_none():
    result = find_uv()
    assert result is None or isinstance(result, str)
