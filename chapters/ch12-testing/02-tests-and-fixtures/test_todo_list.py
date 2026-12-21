import json

import pytest
from todo_list import TodoList


def test_new_list_is_empty(todo_path):
    assert TodoList(todo_path).items == []


def test_add_gives_increasing_ids(todos):
    assert [t.id for t in todos.items] == [1, 2]
    assert todos.add("third").id == 3


def test_add_strips_and_rejects_blank(todos):
    assert todos.add("  walk  ").title == "walk"
    with pytest.raises(ValueError):
        todos.add("   ")


def test_complete(todos):
    todos.complete(1)
    assert [t.title for t in todos.pending()] == ["call the bank"]


def test_complete_unknown_id(todos):
    with pytest.raises(KeyError):
        todos.complete(99)


def test_save_and_reload(todos, todo_path):
    todos.complete(2)
    todos.save()
    assert json.loads(todo_path.read_text())[1] == {
        "id": 2,
        "title": "call the bank",
        "done": True,
    }
    reloaded = TodoList(todo_path)
    assert reloaded.items == todos.items


def test_each_test_gets_a_fresh_list(todos):
    # test_add_gives_increasing_ids added a third item, but not to *this* list
    assert len(todos.items) == 2


@pytest.fixture
def log_file(tmp_path):
    """A yield fixture: code after `yield` is the teardown."""
    file = (tmp_path / "test.log").open("w", encoding="utf-8")
    yield file
    file.close()
    assert file.closed


def test_yield_fixture(log_file):
    log_file.write("hello")
    assert not log_file.closed
