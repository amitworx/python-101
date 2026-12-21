"""Exercise 10.5: reject customers whose email appears more than once."""

import importlib.util
from collections import Counter
from pathlib import Path

_path = (
    Path(__file__).parents[1] / "05-project-record-validator" / "validate_customers.py"
)
_spec = importlib.util.spec_from_file_location("validate_customers", _path)
validator = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validator)


def validate_unique(rows: list[dict[str, str]]):
    good, bad = validator.validate_rows(rows)
    counts = Counter(c.email.lower() for c in good)
    unique = [c for c in good if counts[c.email.lower()] == 1]
    for customer in good:
        if counts[customer.email.lower()] > 1:
            row = next(r for r in rows if r["id"] == str(customer.id))
            bad.append(
                {
                    **row,
                    "errors": f"email: duplicate of another record ({customer.email})",
                }
            )
    return unique, bad


if __name__ == "__main__":
    rows = [
        {
            "id": "1",
            "name": "Asha",
            "email": "a@example.com",
            "phone": "9829012345",
            "signup_date": "2026-01-01",
            "plan": "pro",
            "monthly_spend": "10",
        },
        {
            "id": "2",
            "name": "Asha R",
            "email": "A@example.com",
            "phone": "9829012345",
            "signup_date": "2026-01-02",
            "plan": "pro",
            "monthly_spend": "10",
        },
    ]
    good, bad = validate_unique(rows)
    print(len(good), "clean;", [b["errors"] for b in bad])
