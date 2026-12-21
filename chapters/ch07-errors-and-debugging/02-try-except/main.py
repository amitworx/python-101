"""Chapter 7.2: try, except, else and finally.

Run it:
    uv run chapters/ch07-errors-and-debugging/02-try-except/main.py
"""

import json
from pathlib import Path


def safe_int(text: str, default: int = 0) -> int:
    try:
        return int(text)
    except ValueError:
        return default


def load_settings(path: Path) -> dict:
    """Different errors need different handling; catch each one specifically."""
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}  # no settings file yet: use defaults
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"{path.name} is not valid JSON (line {error.lineno})"
        ) from error
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must contain a JSON object")
    return data


def divide_all(numbers: list[float], by: float) -> tuple[list[float], str]:
    """Shows else (runs only if no error) and finally (always runs)."""
    log = []
    try:
        result = [n / by for n in numbers]
    except ZeroDivisionError:
        log.append("cannot divide by zero")
        result = []
    else:
        log.append(f"divided {len(numbers)} numbers")
    finally:
        log.append("done")
    return result, "; ".join(log)


def main() -> None:
    print(safe_int("42"), safe_int("forty-two"), safe_int("", default=-1))
    print(load_settings(Path("does-not-exist.json")))
    print(divide_all([10, 20], 5))
    print(divide_all([10, 20], 0))


if __name__ == "__main__":
    main()
