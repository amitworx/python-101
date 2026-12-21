"""Fixtures in conftest.py are shared by every test file in this folder (and below)."""

import sys
from pathlib import Path

import pytest

# This repo holds many separate example folders, so the conftest puts its own folder
# on the import path. In a normal project with a package (Chapter 14), you'd simply
# write `from mypackage.todo_list import TodoList`.
sys.path.insert(0, str(Path(__file__).parent))
from todo_list import TodoList  # noqa: E402


@pytest.fixture
def todo_path(tmp_path):
    """A path inside pytest's temporary folder: a new, empty folder for every test."""
    return tmp_path / "todos.json"


@pytest.fixture
def todos(todo_path):
    """A to-do list with two items. Fixtures can use other fixtures."""
    todo_list = TodoList(todo_path)
    todo_list.add("buy milk")
    todo_list.add("call the bank")
    return todo_list
