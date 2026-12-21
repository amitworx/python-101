"""Chapter 13.1: generics — one function or class, many types, still checked.

Run it:
    uv run chapters/ch13-typing/01-generics/main.py
Type-check it:
    uv run mypy --strict chapters/ch13-typing/01-generics/main.py
"""

from collections.abc import Callable, Hashable, Iterable, Sequence
from dataclasses import dataclass, field


def first[T](items: Sequence[T]) -> T:
    """T is a type variable: whatever type goes in, the same type comes out."""
    if not items:
        raise IndexError("empty sequence")
    return items[0]


def group_by[T, K: Hashable](
    items: Iterable[T], key: Callable[[T], K]
) -> dict[K, list[T]]:
    """K: Hashable is an upper bound — K can be any type that can be a dict key."""
    groups: dict[K, list[T]] = {}
    for item in items:
        groups.setdefault(key(item), []).append(item)
    return groups


def total[N: (int, float)](numbers: Iterable[N], start: N) -> N:
    """N: (int, float) is a constraint — N is exactly int or exactly float."""
    result = start
    for n in numbers:
        result += n
    return result


@dataclass
class Stack[T]:
    """A generic class: Stack[int], Stack[str], Stack[Task]..."""

    _items: list[T] = field(default_factory=list)

    def push(self, item: T) -> None:
        self._items.append(item)

    def pop(self) -> T:
        if not self._items:
            raise IndexError("pop from empty stack")
        return self._items.pop()

    def peek(self) -> T | None:
        return self._items[-1] if self._items else None

    def __len__(self) -> int:
        return len(self._items)


type Pair[T] = tuple[T, T]  # a generic type alias
type Matrix = list[list[float]]


def swap[T](pair: Pair[T]) -> Pair[T]:
    return pair[1], pair[0]


@dataclass(frozen=True)
class Result[T]:
    """A value or an error, common in API client code."""

    value: T | None = None
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None


def parse_int(text: str) -> Result[int]:
    try:
        return Result(value=int(text))
    except ValueError:
        return Result(error=f"not a number: {text!r}")


def main() -> None:
    print(first([3, 1, 2]), first("hello"), first((2.5, 1.0)))
    words = ["apple", "avocado", "banana", "blueberry", "cherry"]
    print(group_by(words, key=lambda w: w[0]))
    print(total([1, 2, 3], start=0), total([0.1, 0.2], start=0.0))

    history: Stack[str] = Stack()
    for page in ["home", "products", "cart"]:
        history.push(page)
    print(history.pop(), history.peek(), len(history))

    print(swap(("left", "right")))
    print([parse_int(t) for t in ["42", "4x2"]])


if __name__ == "__main__":
    main()
