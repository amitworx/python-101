"""Exercise 9.5: let members reserve a book that is on loan (a subclass of Library)."""

import importlib.util
from collections import deque
from pathlib import Path

_path = Path(__file__).parents[1] / "05-project-book-tracker" / "tracker.py"
_spec = importlib.util.spec_from_file_location("tracker_project", _path)
tracker = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tracker)


class ReservingLibrary(tracker.Library):
    def __init__(self, name: str) -> None:
        super().__init__(name)
        self._queues: dict[str, deque[str]] = {}

    def reserve(self, isbn: str, member_id: str) -> int:
        """Join the queue for a book; returns your place in the queue."""
        if self.is_available(isbn):
            raise tracker.LibraryError("book is available; just borrow it")
        queue = self._queues.setdefault(isbn, deque())
        queue.append(member_id)
        return len(queue)

    def borrow(self, isbn, member_id, on):
        queue = self._queues.get(isbn)
        if queue and queue[0] != member_id:
            raise tracker.LibraryError(f"reserved for {queue[0]}")
        loan = super().borrow(isbn, member_id, on)
        if queue:
            queue.popleft()
        return loan
