"""Chapter 6.5: regular expressions for beginners.

Run it:
    uv run chapters/ch06-text-and-files/05-regex-basics/main.py
"""

import re

PIN_CODE = re.compile(r"\b\d{6}\b")  # Indian PIN: exactly six digits
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
DATE = re.compile(r"(?P<day>\d{1,2})/(?P<month>\d{1,2})/(?P<year>\d{4})")
INVOICE = re.compile(r"^INV-(\d{4})-(\d{3})$")


def find_pin_codes(text: str) -> list[str]:
    return PIN_CODE.findall(text)


def find_emails(text: str) -> list[str]:
    return [m.group(0) for m in EMAIL.finditer(text)]


def to_iso_dates(text: str) -> str:
    """'15/1/2027' -> '2027-01-15' everywhere in the text."""

    def iso(match: re.Match[str]) -> str:
        day, month, year = int(match["day"]), int(match["month"]), match["year"]
        return f"{year}-{month:02d}-{day:02d}"

    return DATE.sub(iso, text)


def parse_invoice(code: str) -> tuple[int, int] | None:
    match = INVOICE.match(code)
    return (int(match.group(1)), int(match.group(2))) if match else None


def split_sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def main() -> None:
    text = "Office: 302001 Jaipur. Old office 110001. Ph 9876543210. Mail amit.s+books@example.co.in or help@example.com"
    print(find_pin_codes(text))
    print(find_emails(text))
    print(to_iso_dates("Due 15/1/2027, paid 3/02/2027."))
    print(parse_invoice("INV-2027-042"), parse_invoice("INV-27-42"))
    print(split_sentences("Hi there! How are you? I'm fine. Thanks."))
    print(re.sub(r"\s+", " ", "too    many\t\tspaces"))


if __name__ == "__main__":
    main()
