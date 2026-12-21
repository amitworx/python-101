"""Chapter 13.4: deferred annotations (Python 3.14+, PEP 649 and PEP 749).

Annotations are no longer evaluated when a function or class is defined.
They are evaluated only when something asks for them.

Run it:
    uv run chapters/ch13-typing/04-deferred-annotations/main.py
"""

from annotationlib import Format, get_annotations
from dataclasses import dataclass


@dataclass
class Employee:
    name: str
    manager: Employee | None = None  # the class refers to itself: no quotes needed
    team: Team | None = None  # Team is defined further down: still fine


@dataclass
class Team:
    name: str
    members: list[Employee]


def risky(x: UndefinedName) -> None:  # noqa: F821  — defining this does not fail any more
    pass


def main() -> None:
    lead = Employee("Asha")
    dev = Employee("Ravi", manager=lead)
    team = Team("Platform", [lead, dev])
    print(dev.manager.name if dev.manager else None, [m.name for m in team.members])

    print(get_annotations(Employee))
    print(get_annotations(risky, format=Format.STRING))
    print(get_annotations(risky, format=Format.FORWARDREF))
    try:
        get_annotations(risky)  # the default VALUE format really evaluates them
    except NameError as error:
        print("NameError:", error)


if __name__ == "__main__":
    main()
