import shutil

import pytest
from inspect_wheel import PROJECT, build, wheel_files, wheel_metadata


@pytest.mark.skipif(shutil.which("uv") is None, reason="needs the uv command")
def test_build_and_inspect(tmp_path):
    built = build(PROJECT, tmp_path)
    names = [p.name for p in built]
    assert names == ["py101_todo-1.0.0-py3-none-any.whl", "py101_todo-1.0.0.tar.gz"]
    files = wheel_files(built[0])
    assert "py101_todo/cli.py" in files and "py101_todo/py.typed" in files
    assert not any("tests/" in f for f in files)
    meta = wheel_metadata(built[0])
    assert meta["Name"] == ["py101-todo"] and meta["Requires-Python"] == [">=3.14"]
