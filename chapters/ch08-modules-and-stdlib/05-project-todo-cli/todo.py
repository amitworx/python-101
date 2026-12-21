"""Chapter 8.5 mini project: a command-line to-do app with argparse.

Tasks are stored in a JSON file (todo.json in your home folder by default).

Examples:
    uv run chapters/ch08-modules-and-stdlib/05-project-todo-cli/todo.py add "Write chapter 9" --priority high
    uv run chapters/ch08-modules-and-stdlib/05-project-todo-cli/todo.py list
    uv run chapters/ch08-modules-and-stdlib/05-project-todo-cli/todo.py done 1
    uv run chapters/ch08-modules-and-stdlib/05-project-todo-cli/todo.py --help
"""

import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

PRIORITIES = ("low", "normal", "high")
DEFAULT_FILE = Path(os.environ.get("TODO_FILE", Path.home() / "todo.json"))


def load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, tasks: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(tasks, indent=2, ensure_ascii=False), encoding="utf-8")


def next_id(tasks: list[dict]) -> int:
    return max((t["id"] for t in tasks), default=0) + 1


def add(tasks: list[dict], title: str, priority: str, today: date) -> dict:
    task = {
        "id": next_id(tasks),
        "title": title,
        "priority": priority,
        "done": False,
        "added": today.isoformat(),
    }
    tasks.append(task)
    return task


def find(tasks: list[dict], task_id: int) -> dict:
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise LookupError(f"no task with id {task_id}")


def format_tasks(tasks: list[dict], show_all: bool) -> str:
    shown = [t for t in tasks if show_all or not t["done"]]
    if not shown:
        return "Nothing to do. Enjoy your day!"
    order = {p: i for i, p in enumerate(reversed(PRIORITIES))}
    shown.sort(key=lambda t: (t["done"], order[t["priority"]], t["id"]))
    lines = []
    for t in shown:
        mark = "x" if t["done"] else " "
        flag = {"high": "!!", "normal": "  ", "low": " ."}[t["priority"]]
        lines.append(f"[{mark}] {t['id']:>3} {flag} {t['title']}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="todo", description="A tiny to-do list in your terminal."
    )
    parser.add_argument(
        "--file", type=Path, default=DEFAULT_FILE, help="where tasks are stored"
    )
    commands = parser.add_subparsers(dest="command", required=True)

    p_add = commands.add_parser("add", help="add a task")
    p_add.add_argument("title", help="what needs doing")
    p_add.add_argument("-p", "--priority", choices=PRIORITIES, default="normal")

    p_list = commands.add_parser("list", help="show tasks")
    p_list.add_argument(
        "-a", "--all", action="store_true", help="include finished tasks"
    )

    for name, help_text in [
        ("done", "mark a task as finished"),
        ("remove", "delete a task"),
    ]:
        p = commands.add_parser(name, help=help_text)
        p.add_argument("id", type=int)
    return parser


def main(argv: list[str] | None = None, today: date | None = None) -> int:
    args = build_parser().parse_args(argv)
    tasks = load(args.file)
    try:
        match args.command:
            case "add":
                task = add(tasks, args.title, args.priority, today or date.today())
                print(f"Added task {task['id']}: {task['title']}")
            case "list":
                print(format_tasks(tasks, args.all))
                return 0
            case "done":
                find(tasks, args.id)["done"] = True
                print(f"Finished task {args.id}. Well done!")
            case "remove":
                tasks.remove(find(tasks, args.id))
                print(f"Removed task {args.id}.")
    except LookupError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    save(args.file, tasks)
    return 0


if __name__ == "__main__":
    sys.exit(main())
