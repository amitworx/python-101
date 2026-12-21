"""Exercise 8.5: a `clear` command that removes every finished task."""

import importlib.util
from pathlib import Path

_path = Path(__file__).parents[1] / "05-project-todo-cli" / "todo.py"
_spec = importlib.util.spec_from_file_location("todo_project", _path)
todo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(todo)


def clear_finished(path: Path) -> int:
    tasks = todo.load(path)
    remaining = [t for t in tasks if not t["done"]]
    todo.save(path, remaining)
    return len(tasks) - len(remaining)
