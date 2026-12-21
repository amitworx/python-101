"""The `todo` command. `main()` returns an exit code, so tests can call it directly."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from py101_todo import __version__, storage
from py101_todo.core import Priority, Task, TaskError

MARKS = {Priority.HIGH: "!!", Priority.NORMAL: " !", Priority.LOW: "  "}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="todo", description="A tiny to-do list.")
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    parser.add_argument("--file", type=Path, help="where tasks are stored")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="add a task")
    add.add_argument("title")
    add.add_argument(
        "--priority", choices=[p.name.lower() for p in Priority], default="normal"
    )
    add.add_argument("--tag", action="append", default=[], help="repeat for more tags")

    show = sub.add_parser("list", help="show tasks")
    show.add_argument("--tag")
    show.add_argument("--all", action="store_true", help="include finished tasks")

    for name, text in [("done", "mark a task as done"), ("remove", "delete a task")]:
        cmd = sub.add_parser(name, help=text)
        cmd.add_argument("id", type=int, help="the task number shown by `todo list`")
    return parser


def format_task(task: Task) -> str:
    box = "[x]" if task.done else "[ ]"
    tags = "".join(f" #{t}" for t in task.tags)
    return f"{task.id:>3} {box} {MARKS[task.priority]} {task.title}{tags}"


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    path: Path = args.file or storage.default_path()
    tasks = storage.load(path)
    try:
        match args.command:
            case "add":
                task = tasks.add(args.title, Priority[args.priority.upper()], args.tag)
                print(f"Added {task.id}: {task.title}")
            case "list":
                shown = tasks.visible(tag=args.tag, show_done=args.all)
                for task in shown:
                    print(format_task(task))
                if not shown:
                    print("Nothing to do.")
            case "done":
                print(f"Done: {tasks.complete(args.id).title}")
            case "remove":
                print(f"Removed: {tasks.remove(args.id).title}")
    except TaskError as error:
        print(f"todo: {error}", file=sys.stderr)
        return 1
    storage.save(tasks, path)
    return 0
