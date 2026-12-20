"""Exercise 4.4: turn rows into columns."""


def transpose(rows: list[list[int]]) -> list[list[int]]:
    return [[row[i] for row in rows] for i in range(len(rows[0]))] if rows else []


def transpose_zip(rows: list[list[int]]) -> list[list[int]]:
    """The same thing using zip and star-unpacking."""
    return [list(column) for column in zip(*rows, strict=True)]


if __name__ == "__main__":
    print(transpose([[1, 2, 3], [4, 5, 6]]))
