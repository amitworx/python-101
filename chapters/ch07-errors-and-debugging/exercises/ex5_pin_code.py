"""Exercise 7.5: a PIN-code cleaner in the style of the validator project."""

import importlib.util
from pathlib import Path

_path = Path(__file__).parents[1] / "07-project-input-validator" / "validator.py"
_spec = importlib.util.spec_from_file_location("validator_project", _path)
validator = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validator)


def clean_pin_code(value: str) -> str:
    pin = value.replace(" ", "").strip()
    if len(pin) != 6 or not pin.isdigit() or pin.startswith("0"):
        raise validator.ValidationError(
            "pin_code", "must be 6 digits, not starting with 0"
        )
    return pin
