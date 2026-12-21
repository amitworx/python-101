"""Exercise 11.1: a generator that yields the running average."""

from collections.abc import Iterable, Iterator


def running_average(numbers: Iterable[float]) -> Iterator[float]:
    total = 0.0
    for count, number in enumerate(numbers, start=1):
        total += number
        yield round(total / count, 2)


if __name__ == "__main__":
    print(list(running_average([10, 20, 60, 10])))
