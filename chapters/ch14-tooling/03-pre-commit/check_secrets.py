"""Chapter 14.3: a pre-commit hook that blocks commits containing API keys.

pre-commit runs it with the names of the staged files; a non-zero exit code
stops the commit. See .pre-commit-config.yaml in this folder for how it's wired in.

Run it by hand:
    uv run chapters/ch14-tooling/03-pre-commit/check_secrets.py some_file.py
"""

import re
import sys
from collections.abc import Sequence
from pathlib import Path

PATTERNS = {
    "Anthropic API key": re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}"),
    "OpenAI API key": re.compile(r"sk-(?:proj-)?[A-Za-z0-9_-]{32,}"),
    "AWS access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"),
    "Private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}
ALLOW_MARKER = "pragma: allowlist secret"


def find_secrets(text: str) -> list[tuple[int, str]]:
    found = []
    for number, line in enumerate(text.splitlines(), start=1):
        if ALLOW_MARKER in line:
            continue
        for name, pattern in PATTERNS.items():
            if pattern.search(line):
                found.append((number, name))
                break
    return found


def main(argv: Sequence[str] | None = None) -> int:
    files = list(argv if argv is not None else sys.argv[1:])
    problems = 0
    for name in files:
        path = Path(name)
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError, FileNotFoundError:
            continue  # binary or deleted files
        for line, kind in find_secrets(text):
            print(f"{path}:{line}: possible {kind}")
            problems += 1
    if problems:
        print(f"\n{problems} possible secret(s). Move them to .env (Chapter 15).")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
