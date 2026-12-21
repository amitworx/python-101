"""Chapter 6.1: string methods for everyday text cleanup.

Run it:
    uv run chapters/ch06-text-and-files/01-string-methods/main.py
"""


def normalise_whitespace(text: str) -> str:
    """Collapse runs of spaces, tabs and newlines into single spaces."""
    return " ".join(text.split())


def slugify(title: str) -> str:
    """'Hello, World! 2027' -> 'hello-world-2027' (for URLs and file names)."""
    kept = "".join(ch if ch.isalnum() else " " for ch in title.lower())
    return "-".join(kept.split())


def mask_card(number: str) -> str:
    """Show only the last 4 digits of a card number."""
    digits = number.replace(" ", "").replace("-", "")
    return "*" * (len(digits) - 4) + digits[-4:]


def parse_key_value(line: str) -> tuple[str, str]:
    """'Name = Amit' -> ('name', 'Amit'). partition splits on the FIRST '='."""
    key, sep, value = line.partition("=")
    if not sep:
        raise ValueError(f"no '=' in {line!r}")
    return key.strip().lower(), value.strip()


def main() -> None:
    messy = "   Python\t is   \n fun  "
    print(repr(messy.strip()), "|", repr(normalise_whitespace(messy)))
    print("report.pdf".endswith(".pdf"), "INV-2027-001".startswith("INV"))
    print("python".center(12, "*"), "42".zfill(5), "7".rjust(3))
    print(["a", "b", "", "c"], ["one", "two", "three"])
    print(" | ".join(["Jaipur", "Delhi", "Mumbai"]))
    print("banana".count("a"), "banana".find("n"), "banana".find("z"))
    print("Hello".removeprefix("He"), "draft.txt".removesuffix(".txt"))
    print("Straße".casefold(), "STRASSE".casefold(), "straße".upper())
    print(slugify("Python 101: From Zero to AI!"))
    print(mask_card("4111 1111 1111 1234"))
    print(parse_key_value("  Name = Amit = Sharma "))


if __name__ == "__main__":
    main()
