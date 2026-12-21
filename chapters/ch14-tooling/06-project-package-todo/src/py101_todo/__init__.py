"""py101-todo: a tiny command-line to-do list."""

from importlib.metadata import PackageNotFoundError, version

from py101_todo.core import Priority, Task, TaskList

try:
    __version__ = version("py101-todo")
except PackageNotFoundError:  # running from a source checkout that isn't installed
    __version__ = "0.0.0"

__all__ = ["Priority", "Task", "TaskList", "__version__"]
