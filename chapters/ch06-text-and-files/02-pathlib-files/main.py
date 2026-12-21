"""Chapter 6.2: reading and writing files with pathlib and `with`.

Run it (it works in a temporary folder and cleans up after itself):
    uv run chapters/ch06-text-and-files/02-pathlib-files/main.py
"""

import tempfile
from pathlib import Path


def write_journal(folder: Path, entries: list[str]) -> Path:
    """Create folder/journal/today.txt with one entry per line."""
    path = folder / "journal" / "today.txt"  # / joins path parts on any OS
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(entries) + "\n", encoding="utf-8")
    return path


def append_line(path: Path, line: str) -> None:
    with path.open("a", encoding="utf-8") as file:  # "a" = append
        file.write(line + "\n")


def count_lines_matching(path: Path, word: str) -> int:
    """Read a file line by line, which works even for huge files."""
    count = 0
    with path.open(encoding="utf-8") as file:
        for line in file:
            if word.lower() in line.lower():
                count += 1
    return count


def describe(path: Path) -> dict[str, str]:
    return {
        "name": path.name,
        "stem": path.stem,
        "suffix": path.suffix,
        "parent": path.parent.name,
        "exists": str(path.exists()),
    }


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        path = write_journal(folder, ["Learned pathlib", "Read a CSV file"])
        append_line(path, "Learned about with blocks")
        print(path.read_text(encoding="utf-8"))
        print("lines with 'learned':", count_lines_matching(path, "learned"))
        print(describe(path))
        for txt in sorted(folder.rglob("*.txt")):  # search recursively
            print("found:", txt.relative_to(folder))
    print("home folder:", Path.home())
    print("this script:", Path(__file__).name)


if __name__ == "__main__":
    main()
