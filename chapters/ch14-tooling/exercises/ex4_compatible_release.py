"""Exercise 14.4: add the ~= ("compatible release") operator to the CI matrix helper."""

import importlib.util
from pathlib import Path

_path = Path(__file__).parents[1] / "05-github-actions" / "matrix.py"
_spec = importlib.util.spec_from_file_location("matrix_helper", _path)
matrix = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(matrix)


def versions_for(requires_python: str) -> list[str]:
    """~=3.14 means >=3.14,<4 (any later 3.x); ~=3.14.1 means >=3.14.1,==3.14.*."""
    parts = []
    for spec in requires_python.replace(" ", "").split(","):
        if spec.startswith("~="):
            numbers = spec[2:].split(".")
            if len(numbers) == 2:
                parts += [f">={spec[2:]}", f"<{int(numbers[0]) + 1}.0"]
            else:
                parts += [f"=={numbers[0]}.{numbers[1]}.*"]
        else:
            parts.append(spec)
    return matrix.versions_for(",".join(parts))


if __name__ == "__main__":
    print(versions_for("~=3.13"), versions_for("~=3.14.2"))
