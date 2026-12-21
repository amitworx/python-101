"""Exercise 14.1: bump the version in a pyproject.toml (semantic versioning)."""

import re
import tomllib
from typing import Literal

type Part = Literal["major", "minor", "patch"]


def next_version(version: str, part: Part) -> str:
    major, minor, patch = (int(x) for x in version.split("."))
    match part:
        case "major":
            return f"{major + 1}.0.0"
        case "minor":
            return f"{major}.{minor + 1}.0"
        case "patch":
            return f"{major}.{minor}.{patch + 1}"


def bump(pyproject_text: str, part: Part) -> tuple[str, str]:
    """Return (new_version, new_text). Only the [project] version line changes."""
    old = tomllib.loads(pyproject_text)["project"]["version"]
    new = next_version(old, part)
    pattern = re.compile(rf'^(version\s*=\s*")({re.escape(old)})(")', re.MULTILINE)
    text, count = pattern.subn(rf"\g<1>{new}\g<3>", pyproject_text, count=1)
    if count != 1:
        raise ValueError("couldn't find the version line")
    return new, text


if __name__ == "__main__":
    sample = '[project]\nname = "demo"\nversion = "1.4.2"\n'
    for part in ("patch", "minor", "major"):
        print(part, bump(sample, part)[0])
