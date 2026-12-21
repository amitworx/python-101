"""Chapter 14.5: work out which Python versions CI should test, from requires-python.

Run it:
    uv run chapters/ch14-tooling/05-github-actions/matrix.py ">=3.13"
"""

import json
import re
import sys

SUPPORTED = ["3.12", "3.13", "3.14", "3.15"]  # versions still receiving updates


def versions_for(requires_python: str, supported: list[str] = SUPPORTED) -> list[str]:
    """Handle the common forms: '>=3.13', '>=3.13,<3.15', '==3.14.*'."""

    def key(v: str) -> tuple[int, ...]:
        return tuple(int(part) for part in v.split("."))

    chosen = list(supported)
    for spec in requires_python.replace(" ", "").split(","):
        match = re.fullmatch(r"(>=|<|==)(\d+\.\d+)(\.\*)?", spec)
        if not match:
            raise ValueError(f"unsupported specifier: {spec}")
        op, version, _ = match.groups()
        if op == ">=":
            chosen = [v for v in chosen if key(v) >= key(version)]
        elif op == "<":
            chosen = [v for v in chosen if key(v) < key(version)]
        else:
            chosen = [v for v in chosen if v == version]
    return chosen


def main(argv: list[str]) -> None:
    spec = argv[1] if len(argv) > 1 else ">=3.14"
    print(json.dumps({"python-version": versions_for(spec)}))


if __name__ == "__main__":
    main(sys.argv)
