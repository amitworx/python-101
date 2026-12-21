"""Chapter 7.1: reading a traceback.

Run it and read the error from the bottom up:
    uv run chapters/ch07-errors-and-debugging/01-reading-tracebacks/main.py
"""


def average(marks: list[int]) -> float:
    return sum(marks) / len(marks)


def class_report(classes: dict[str, list[int]]) -> list[str]:
    lines = []
    for name, marks in classes.items():
        lines.append(f"{name}: {average(marks):.1f}")
    return lines


def main() -> None:
    classes = {"10-A": [78, 91, 85], "10-B": [66, 72], "10-C": []}
    for line in class_report(classes):
        print(line)


if __name__ == "__main__":
    main()
