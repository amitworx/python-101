import os

import pytest
from main import Timer, atomic_write, env_var


def test_timer_reports_failure_and_reraises(capsys):
    with pytest.raises(ValueError), Timer("x"):
        raise ValueError
    assert "[x] failed" in capsys.readouterr().out


def test_env_var_restores(monkeypatch):
    monkeypatch.delenv("CH11_TEST", raising=False)
    with env_var("CH11_TEST", "1"):
        assert os.environ["CH11_TEST"] == "1"
    assert "CH11_TEST" not in os.environ
    monkeypatch.setenv("CH11_TEST", "old")
    with pytest.raises(KeyError), env_var("CH11_TEST", "new"):
        raise KeyError
    assert os.environ["CH11_TEST"] == "old"


def test_atomic_write(tmp_path):
    path = tmp_path / "a.txt"
    with atomic_write(path) as f:
        f.write("good")
    with pytest.raises(RuntimeError), atomic_write(path) as f:
        f.write("bad")
        raise RuntimeError
    assert path.read_text() == "good"
    assert list(tmp_path.iterdir()) == [path]
