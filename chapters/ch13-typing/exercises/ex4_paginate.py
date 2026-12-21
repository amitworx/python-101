"""Exercise 13.4: a generic paginator."""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Page[T]:
    number: int
    items: Sequence[T]
    total_pages: int

    @property
    def has_next(self) -> bool:
        return self.number < self.total_pages


def paginate[T](items: Sequence[T], page_size: int) -> Iterator[Page[T]]:
    if page_size < 1:
        raise ValueError("page_size must be at least 1")
    total_pages = max(1, -(-len(items) // page_size))  # ceiling division
    for number in range(1, total_pages + 1):
        start = (number - 1) * page_size
        yield Page(number, items[start : start + page_size], total_pages)


if __name__ == "__main__":
    for page in paginate(["a", "b", "c", "d", "e"], 2):
        print(page.number, list(page.items), page.has_next)
