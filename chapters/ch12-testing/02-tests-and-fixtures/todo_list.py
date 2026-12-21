"""Chapter 12.2: a small class to test — a to-do list saved as JSON.

Run it:
    uv run chapters/ch12-testing/02-tests-and-fixtures/todo_list.py
"""

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Todo:
    id: int
    title: str
    done: bool = False


class TodoList:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.items: list[Todo] = []
        if path.exists():
            self.items = [
                Todo(**d) for d in json.loads(path.read_text(encoding="utf-8"))
            ]

    def add(self, title: str) -> Todo:
        title = title.strip()
        if not title:
            raise ValueError("title can't be empty")
        todo = Todo(id=max((t.id for t in self.items), default=0) + 1, title=title)
        self.items.append(todo)
        return todo

    def complete(self, todo_id: int) -> None:
        for todo in self.items:
            if todo.id == todo_id:
                todo.done = True
                return
        raise KeyError(todo_id)

    def pending(self) -> list[Todo]:
        return [t for t in self.items if not t.done]

    def save(self) -> None:
        self.path.write_text(
            json.dumps([asdict(t) for t in self.items], indent=2), encoding="utf-8"
        )


def main() -> None:
    path = Path("todos-demo.json")
    todos = TodoList(path)
    todos.add("write chapter 12")
    todos.add("review chapter 11")
    todos.complete(2)
    todos.save()
    print([t.title for t in TodoList(path).pending()])
    path.unlink()


if __name__ == "__main__":
    main()
