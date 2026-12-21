"""The to-do logic. No files, no printing: easy to test."""

from dataclasses import dataclass, field
from datetime import date
from enum import IntEnum


class Priority(IntEnum):
    LOW = 1
    NORMAL = 2
    HIGH = 3


@dataclass
class Task:
    id: int
    title: str
    priority: Priority = Priority.NORMAL
    tags: list[str] = field(default_factory=list)
    done: bool = False
    created: date = field(default_factory=date.today)


class TaskError(Exception):
    """A problem the user can fix, such as an unknown task number."""


class TaskList:
    def __init__(self, tasks: list[Task] | None = None) -> None:
        self.tasks = tasks or []

    def add(
        self,
        title: str,
        priority: Priority = Priority.NORMAL,
        tags: list[str] | None = None,
        today: date | None = None,
    ) -> Task:
        title = " ".join(title.split())
        if not title:
            raise TaskError("a task needs a title")
        next_id = max((t.id for t in self.tasks), default=0) + 1
        task = Task(next_id, title, priority, sorted(set(tags or [])))
        if today is not None:
            task.created = today
        self.tasks.append(task)
        return task

    def get(self, task_id: int) -> Task:
        for task in self.tasks:
            if task.id == task_id:
                return task
        raise TaskError(f"no task number {task_id}")

    def complete(self, task_id: int) -> Task:
        task = self.get(task_id)
        task.done = True
        return task

    def remove(self, task_id: int) -> Task:
        task = self.get(task_id)
        self.tasks.remove(task)
        return task

    def visible(self, tag: str | None = None, show_done: bool = False) -> list[Task]:
        """Open tasks first, highest priority first, then oldest first."""
        chosen = [
            t
            for t in self.tasks
            if (show_done or not t.done) and (tag is None or tag in t.tags)
        ]
        return sorted(chosen, key=lambda t: (t.done, -t.priority, t.id))
