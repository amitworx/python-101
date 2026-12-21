"""Chapter 8.1: how imports work.

Run it:
    uv run chapters/ch08-modules-and-stdlib/01-imports-and-lazy-imports/main.py
"""

import math  # import a whole module
import sys
from datetime import date  # import one name from a module
from pathlib import Path as P  # import with a different local name
from statistics import mean, median

import helpers  # our own module, in the same folder


def import_facts() -> dict[str, object]:
    return {
        "math.pi": round(math.pi, 5),
        "today type": type(date.today()).__name__,
        "P is Path": P.__name__,
        "mean/median": (mean([3, 5, 10]), median([3, 5, 10])),
        "helpers says": helpers.shout("hello"),
        "helpers.__name__": helpers.__name__,
        "this file's __name__": __name__,
        "math cached in sys.modules": "math" in sys.modules,
    }


def main() -> None:
    for key, value in import_facts().items():
        print(f"{key:<28}{value}")
    print("First places Python searches for modules:")
    for folder in sys.path[:3]:
        print("  ", folder)


if __name__ == "__main__":
    main()
