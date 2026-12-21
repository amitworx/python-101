"""Exercise 12.4: send due-date reminders — tested with Mock, no real email sent."""

from collections.abc import Callable
from datetime import date, timedelta


def send_reminders(
    tasks: list[dict],
    send_email: Callable[[str, str, str], None],
    today: date,
) -> int:
    """Email each owner whose task is due tomorrow. Returns how many were sent."""
    tomorrow = today + timedelta(days=1)
    sent = 0
    for task in tasks:
        if task["due"] == tomorrow and not task.get("done"):
            send_email(
                task["owner"],
                f"Due tomorrow: {task['title']}",
                f"Hi! '{task['title']}' is due on {tomorrow:%d %b}.",
            )
            sent += 1
    return sent
