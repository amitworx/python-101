"""Chapter 14.2: ruff — run the linter and formatter on some messy code.

Run it:
    uv run chapters/ch14-tooling/02-ruff/main.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

MESSY = """\
import os, sys
from typing import List
def average(numbers : List[float]=[]):
    if len(numbers)==0: return None
    total=0
    for i in range(len(numbers)):
        total+=numbers[i]
    unused = 42
    return total/len(numbers)
"""


def ruff(*args: str) -> subprocess.CompletedProcess[str]:
    """Run ruff from the current environment, whatever the operating system."""
    return subprocess.run(
        [sys.executable, "-m", "ruff", *args, "--no-cache"],
        capture_output=True,
        text=True,
    )


def lint(source: str, rules: str = "E,F,I,UP,B,SIM") -> list[str]:
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "messy.py"
        path.write_text(source, encoding="utf-8")
        result = ruff(
            "check",
            str(path),
            "--select",
            rules,
            "--output-format",
            "concise",
            "--quiet",
        )
    return [line.split("messy.py:", 1)[1] for line in result.stdout.splitlines()]


def fix_and_format(source: str) -> str:
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "messy.py"
        path.write_text(source, encoding="utf-8")
        ruff("check", str(path), "--select", "E,F,I,UP", "--fix", "--quiet")
        ruff("format", str(path), "--quiet")
        return path.read_text(encoding="utf-8")


def main() -> None:
    print("Problems found:")
    for line in lint(MESSY):
        print(" ", line)
    print("\nAfter `ruff check --fix` and `ruff format`:\n")
    print(fix_and_format(MESSY))


if __name__ == "__main__":
    main()
