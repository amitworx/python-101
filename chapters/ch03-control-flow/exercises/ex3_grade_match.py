"""Exercise 3.3: the grade function rewritten with match and guards."""


def grade(marks: int) -> str:
    match marks:
        case m if not 0 <= m <= 100:
            raise ValueError(f"marks must be 0 to 100, got {m}")
        case m if m >= 90:
            return "A"
        case m if m >= 75:
            return "B"
        case m if m >= 60:
            return "C"
        case m if m >= 40:
            return "D"
        case _:
            return "F"


# Verdict: if/elif reads better here. match shines when you check the SHAPE
# of data (lists, dicts, tuples), not when every case is a numeric comparison.
