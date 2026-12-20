"""Chapter 2.2: strings and f-strings.

Run it:
    uv run chapters/ch02-values-and-types/02-strings-and-fstrings/main.py
"""

from datetime import date


def receipt_line(item: str, quantity: int, price: float) -> str:
    """One aligned line of a receipt: name left, quantity right, total with 2 places."""
    return f"{item:<12}{quantity:>3} x {price:>8,.2f} = {quantity * price:>10,.2f}"


def initials(full_name: str) -> str:
    """'ada lovelace' -> 'A.L.'"""
    return "".join(f"{word[0].upper()}." for word in full_name.split())


def main() -> None:
    city = "Jaipur"
    print(city[0], city[-1], city[0:3], len(city))  # indexing and slicing
    print(city.upper(), city.lower(), city.replace("pur", "-pur"))

    quote = 'She said "Python" and left.'
    path = r"C:\new\table"  # raw string: backslashes stay as typed
    print(quote)
    print(path)

    poem = """Line one
Line two"""
    print(poem)

    # f-strings: formatting numbers, alignment, dates, and the = debug helper.
    price = 1234567.891
    ratio = 0.4567
    today = date(2027, 1, 15)
    print(f"{price:,.2f}")  # thousands separator, 2 decimals
    print(f"{ratio:.1%}")  # as a percentage
    print(f"[{city:^12}]")  # centred in 12 characters
    print(f"{today:%d %B %Y}")  # date formatting
    print(f"{price=:.1f}")  # shows the expression and its value

    print(receipt_line("Notebook", 3, 45.5))
    print(receipt_line("Pen", 10, 12))
    print(initials("ada lovelace"))


if __name__ == "__main__":
    main()
