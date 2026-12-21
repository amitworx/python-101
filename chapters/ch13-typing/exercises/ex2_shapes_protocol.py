"""Exercise 13.2: a protocol instead of a base class."""

import math
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol


class HasArea(Protocol):
    def area(self) -> float: ...


@dataclass
class Circle:
    radius: float

    def area(self) -> float:
        return math.pi * self.radius**2


@dataclass
class Plot:
    """A piece of land — not a 'shape' class at all, but it has an area."""

    length_m: float
    width_m: float

    def area(self) -> float:
        return self.length_m * self.width_m


def largest[S: HasArea](things: Iterable[S]) -> S:
    return max(things, key=lambda thing: thing.area())


if __name__ == "__main__":
    # A mixed list is inferred as list[object], so say what it holds:
    things: list[HasArea] = [Circle(2), Plot(3, 5), Circle(1)]
    print(largest(things))
