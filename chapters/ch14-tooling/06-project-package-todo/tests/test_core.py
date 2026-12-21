from datetime import date

import pytest

from py101_todo import Priority, TaskList, __version__
from py101_todo.core import TaskError


@pytest.fixture
def tasks() -> TaskList:
    t = TaskList()
    t.add("buy milk", tags=["home"])
    t.add("file taxes", Priority.HIGH, today=date(2027, 7, 1))
    t.add("read", Priority.LOW)
    return t


def test_version_comes_from_installed_metadata() -> None:
    assert __version__ == "1.0.0"


def test_add_tidies_title_and_tags() -> None:
    task = TaskList().add("  plan   trip ", tags=["travel", "travel", "fun"])
    assert task.title == "plan trip" and task.tags == ["fun", "travel"]


def test_blank_title() -> None:
    with pytest.raises(TaskError):
        TaskList().add("   ")


def test_visible_order(tasks: TaskList) -> None:
    assert [t.title for t in tasks.visible()] == ["file taxes", "buy milk", "read"]
    tasks.complete(2)
    assert [t.id for t in tasks.visible()] == [1, 3]
    assert [t.id for t in tasks.visible(show_done=True)] == [1, 3, 2]
    assert [t.id for t in tasks.visible(tag="home")] == [1]


def test_unknown_id(tasks: TaskList) -> None:
    with pytest.raises(TaskError, match="no task number 9"):
        tasks.remove(9)
