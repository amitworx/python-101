"""Exercise 6.1: read names, tidy them, drop blanks and duplicates, write them back sorted."""

from pathlib import Path


def clean_names_file(source: Path, target: Path) -> int:
    seen: dict[str, str] = {}
    for line in source.read_text(encoding="utf-8").splitlines():
        name = " ".join(line.split()).title()
        if name:
            seen.setdefault(name.casefold(), name)
    names = sorted(seen.values())
    target.write_text("\n".join(names) + "\n", encoding="utf-8")
    return len(names)
