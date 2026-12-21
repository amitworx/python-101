"""Chapter 6.3: text encodings, and UTF-8 as the default in Python 3.15.

Run it:
    uv run chapters/ch06-text-and-files/03-utf8-default/main.py
"""

import locale
import sys
import tempfile
from pathlib import Path

GREETINGS = "नमस्ते • Hello • こんにちは • ₹1,499 • 😀"


def byte_report(text: str) -> list[str]:
    """Show how many bytes each character takes in UTF-8."""
    return [f"{ch!r}: {len(ch.encode('utf-8'))} byte(s)" for ch in text]


def round_trip(folder: Path, text: str, encoding: str = "utf-8") -> str:
    path = folder / "greetings.txt"
    path.write_text(text, encoding=encoding)
    return path.read_text(encoding=encoding)


def main() -> None:
    print(GREETINGS)
    print(
        "characters:", len(GREETINGS), "| UTF-8 bytes:", len(GREETINGS.encode("utf-8"))
    )
    for line in byte_report("Aé₹😀"):
        print("  ", line)
    print("Python:", sys.version.split()[0])
    print("UTF-8 mode on?", bool(sys.flags.utf8_mode))
    print("default file encoding:", locale.getencoding(), "(ignored in UTF-8 mode)")
    with tempfile.TemporaryDirectory() as tmp:
        print("round trip ok?", round_trip(Path(tmp), GREETINGS) == GREETINGS)
    try:
        GREETINGS.encode("ascii")
    except UnicodeEncodeError as error:
        print("ASCII can't hold it:", error.reason)


if __name__ == "__main__":
    main()
