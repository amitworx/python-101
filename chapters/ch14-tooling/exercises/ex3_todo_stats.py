"""Exercise 14.3: a `stats` report for the py101-todo package (installed by uv sync)."""

from collections import Counter

from py101_todo import Priority, TaskList


def stats(tasks: TaskList) -> str:
    open_tasks = [t for t in tasks.tasks if not t.done]
    by_priority = Counter(t.priority for t in open_tasks)
    done = len(tasks.tasks) - len(open_tasks)
    percent = round(100 * done / len(tasks.tasks)) if tasks.tasks else 0
    lines = [f"{len(open_tasks)} open, {done} done ({percent}% complete)"]
    lines += [
        f"  {p.name.lower():<6} {by_priority[p]}"
        for p in sorted(Priority, reverse=True)
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    t = TaskList()
    t.add("a", Priority.HIGH)
    t.add("b")
    t.add("c")
    t.complete(3)
    print(stats(t))
