"""Chapter 3.2: for loops with range, enumerate and zip.

Run it:
    uv run chapters/ch03-control-flow/02-for-loops/main.py
"""


def multiplication_table(number: int, up_to: int = 10) -> list[str]:
    """Lines like '7 x 3 = 21' for 1 up to `up_to`."""
    lines = []
    for i in range(1, up_to + 1):
        lines.append(f"{number} x {i:>2} = {number * i:>3}")
    return lines


def total_and_count_above(values: list[float], threshold: float) -> tuple[float, int]:
    """The accumulator pattern: start empty, update inside the loop."""
    total = 0.0
    count = 0
    for value in values:
        total += value
        if value > threshold:
            count += 1
    return total, count


def ranked(names: list[str]) -> list[str]:
    """enumerate gives a position number with each item."""
    return [f"{position}. {name}" for position, name in enumerate(names, start=1)]


def report_card(subjects: list[str], marks: list[int]) -> list[str]:
    """zip walks two lists side by side; strict=True catches length mismatches."""
    lines = []
    for subject, mark in zip(subjects, marks, strict=True):
        lines.append(f"{subject:<10}{mark:>4}")
    return lines


def main() -> None:
    print("\n".join(multiplication_table(7, 5)))

    for letter in "Hi!":
        print("letter:", letter)

    print("range(5)        ->", list(range(5)))
    print("range(2, 8)     ->", list(range(2, 8)))
    print("range(10, 0, -3)->", list(range(10, 0, -3)))

    rainfall = [12.5, 0.0, 33.1, 8.4, 41.0]
    total, heavy_days = total_and_count_above(rainfall, 30)
    print(f"Rain this week: {total} mm, heavy days: {heavy_days}")

    print("\n".join(ranked(["Asha", "Ravi", "Meera"])))
    print("\n".join(report_card(["Maths", "Science", "English"], [91, 78, 85])))


if __name__ == "__main__":
    main()
