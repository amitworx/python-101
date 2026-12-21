"""Exercise 12.2: Roman numerals, tested with parametrize."""

VALUES = [
    (1000, "M"),
    (900, "CM"),
    (500, "D"),
    (400, "CD"),
    (100, "C"),
    (90, "XC"),
    (50, "L"),
    (40, "XL"),
    (10, "X"),
    (9, "IX"),
    (5, "V"),
    (4, "IV"),
    (1, "I"),
]


def to_roman(number: int) -> str:
    if not 0 < number < 4000:
        raise ValueError("Roman numerals cover 1 to 3999")
    result = []
    for value, letters in VALUES:
        count, number = divmod(number, value)
        result.append(letters * count)
    return "".join(result)


def from_roman(text: str) -> int:
    lookup = {letters: value for value, letters in VALUES}
    total, i = 0, 0
    while i < len(text):
        if text[i : i + 2] in lookup:
            total += lookup[text[i : i + 2]]
            i += 2
        elif text[i] in lookup:
            total += lookup[text[i]]
            i += 1
        else:
            raise ValueError(f"not a Roman numeral: {text!r}")
    if to_roman(total) != text:
        raise ValueError(f"not a valid Roman numeral: {text!r}")
    return total
