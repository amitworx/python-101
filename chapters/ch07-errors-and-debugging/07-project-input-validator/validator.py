"""Chapter 7.7 mini project: a robust input validator.

Validates a registration record, collects every problem in one go, and offers
an interactive prompt that keeps asking until each answer is valid.

Run it:
    uv run chapters/ch07-errors-and-debugging/07-project-input-validator/validator.py
"""

import logging
import re
from collections.abc import Callable
from datetime import date

logger = logging.getLogger(__name__)

MOBILE = re.compile(r"^[6-9]\d{9}$")  # Indian mobile numbers
EMAIL = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")


class ValidationError(ValueError):
    """One field failed a check."""

    def __init__(self, field: str, message: str) -> None:
        self.field = field
        self.message = message
        super().__init__(f"{field}: {message}")


def clean_name(value: str) -> str:
    name = " ".join(value.split())
    if len(name) < 2:
        raise ValidationError("name", "must be at least 2 characters")
    if not all(
        part.replace("-", "").replace("'", "").isalpha() for part in name.split()
    ):
        raise ValidationError("name", "may only contain letters, spaces, - and '")
    return name


def clean_email(value: str) -> str:
    email = value.strip().lower()
    if not EMAIL.match(email):
        raise ValidationError("email", "doesn't look like an email address")
    return email


def clean_mobile(value: str) -> str:
    digits = re.sub(r"[\s-]", "", value.strip())
    digits = digits.removeprefix("+91")
    if not MOBILE.match(digits):
        raise ValidationError("mobile", "must be a 10-digit Indian mobile number")
    return digits


def clean_birth_date(value: str, today: date | None = None) -> date:
    today = today or date.today()
    try:
        born = date.fromisoformat(value.strip())
    except ValueError:
        raise ValidationError("birth_date", "use the format YYYY-MM-DD") from None
    if born > today:
        raise ValidationError("birth_date", "can't be in the future")
    age = today.year - born.year - ((today.month, today.day) < (born.month, born.day))
    if age < 18:
        raise ValidationError("birth_date", f"must be 18 or older (age {age})")
    return born


CLEANERS: dict[str, Callable[[str], object]] = {
    "name": clean_name,
    "email": clean_email,
    "mobile": clean_mobile,
    "birth_date": clean_birth_date,
}


def validate(record: dict[str, str]) -> dict[str, object]:
    """Clean every field. Raise one ExceptionGroup listing ALL problems."""
    cleaned: dict[str, object] = {}
    problems: list[ValidationError] = []
    for field, cleaner in CLEANERS.items():
        try:
            cleaned[field] = cleaner(record.get(field, ""))
        except ValidationError as error:
            problems.append(error)
    if problems:
        logger.info("rejected record with %d problem(s)", len(problems))
        raise ExceptionGroup("invalid record", problems)
    return cleaned


def ask_field(
    field: str, ask: Callable[[str], str] = input, say: Callable[[str], None] = print
) -> object:
    """Keep asking for one field until the answer passes its check."""
    while True:
        try:
            return CLEANERS[field](ask(f"{field.replace('_', ' ').title()}: "))
        except ValidationError as error:
            say(f"  ✗ {error.message}. Please try again.")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    bad = {"name": "A", "email": "amit@", "mobile": "12345", "birth_date": "2015-02-30"}
    try:
        validate(bad)
    except* ValidationError as group:
        print("Problems found:")
        for error in group.exceptions:
            print(f"  - {error}")
    print("\nNow enter a record:")
    record = {field: ask_field(field) for field in CLEANERS}
    print("Saved:", record)


if __name__ == "__main__":
    main()
