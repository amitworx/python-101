"""Chapter 4.5: unpacking inside comprehensions (Python 3.15+, PEP 798).

Run it (needs Python 3.15 or newer):
    uv run chapters/ch04-collections/05-comprehensions/unpacking_315.py
"""


def flatten(rows: list[list[int]]) -> list[int]:
    return [*row for row in rows]


def merge_all(dicts: list[dict[str, int]]) -> dict[str, int]:
    return {**d for d in dicts}


if __name__ == "__main__":
    print(flatten([[1, 2], [3], [4, 5, 6]]))
    print(merge_all([{"a": 1}, {"b": 2}, {"a": 3}]))
