import json
from pathlib import Path

import pytest

from py101_todo.cli import main


@pytest.fixture
def store(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "todo.json"
    monkeypatch.setenv("PY101_TODO_FILE", str(path))
    return path


def test_full_session(store: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["add", "Write chapter 14", "--priority", "high"]) == 0
    assert main(["add", "Buy milk", "--tag", "home"]) == 0
    assert main(["done", "2"]) == 0
    assert main(["list", "--all"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[-2:] == ["  1 [ ] !! Write chapter 14", "  2 [x]  ! Buy milk #home"]
    saved = json.loads(store.read_text(encoding="utf-8"))
    assert saved[1]["done"] is True and saved[0]["priority"] == 3


def test_errors_go_to_stderr_with_exit_code_1(
    store: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["done", "5"]) == 1
    assert capsys.readouterr().err == "todo: no task number 5\n"
    assert not store.exists()


def test_empty_list(store: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["list"]) == 0
    assert capsys.readouterr().out == "Nothing to do.\n"


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])
    assert exit_info.value.code == 0
    assert capsys.readouterr().out == "todo 1.0.0\n"
