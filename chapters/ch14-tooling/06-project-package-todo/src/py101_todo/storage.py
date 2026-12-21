"""Saving and loading tasks as JSON."""

import json
import os
from dataclasses import asdict
from datetime import date
from pathlib import Path
from typing import Any

from py101_todo.core import Priority, Task, TaskList

ENV_VAR = "PY101_TODO_FILE"


def default_path() -> Path:
    return Path(os.environ.get(ENV_VAR, Path.home() / ".py101-todo.json"))


def _to_task(raw: dict[str, Any]) -> Task:
    return Task(
        id=int(raw["id"]),
        title=str(raw["title"]),
        priority=Priority(raw.get("priority", Priority.NORMAL)),
        tags=list(raw.get("tags", [])),
        done=bool(raw.get("done", False)),
        created=date.fromisoformat(raw["created"]),
    )


def load(path: Path) -> TaskList:
    if not path.exists():
        return TaskList()
    data = json.loads(path.read_text(encoding="utf-8"))
    return TaskList([_to_task(item) for item in data])


def save(tasks: TaskList, path: Path) -> None:
    rows = [asdict(t) | {"created": t.created.isoformat()} for t in tasks.tasks]
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    temp.replace(path)  # atomic: never leaves a half-written file
