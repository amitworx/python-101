"""Exercise 14.2: a pre-commit hook that stops commits with leftover debugging code."""

import ast
import sys
from collections.abc import Sequence
from pathlib import Path

FORBIDDEN_CALLS = {"breakpoint"}
FORBIDDEN_IMPORTS = {"pdb", "ipdb"}


def problems_in(source: str) -> list[tuple[int, str]]:
    """Use the ast module so comments and strings that *mention* breakpoint() are ignored."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if (
            isinstance(node, ast.Call)
            and getattr(node.func, "id", None) in FORBIDDEN_CALLS
        ):
            found.append((node.lineno, "breakpoint() call"))
        elif isinstance(node, ast.Import):
            found += [
                (node.lineno, f"import {a.name}")
                for a in node.names
                if a.name in FORBIDDEN_IMPORTS
            ]
    return sorted(found)


def main(argv: Sequence[str] | None = None) -> int:
    status = 0
    for name in argv if argv is not None else sys.argv[1:]:
        if not name.endswith(".py"):
            continue
        for line, what in problems_in(Path(name).read_text(encoding="utf-8")):
            print(f"{name}:{line}: remove {what}")
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
