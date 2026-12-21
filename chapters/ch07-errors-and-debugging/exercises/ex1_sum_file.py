"""Exercise 7.1: add up the numbers in a file, skipping and reporting bad lines."""

from pathlib import Path


def sum_file(path: Path) -> tuple[float, list[str]]:
    total = 0.0
    problems = []
    with path.open(encoding="utf-8") as file:
        for line_no, line in enumerate(file, start=1):
            text = line.strip()
            if not text or text.startswith("#"):
                continue
            try:
                total += float(text)
            except ValueError:
                problems.append(f"line {line_no}: {text!r} is not a number")
    return total, problems
