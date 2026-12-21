"""Chapter 6.6 mini project: a CSV expense report.

Reads an expenses CSV, skips and reports bad rows, totals spending by category,
and writes both a text report and a JSON summary.

Run it:
    uv run chapters/ch06-text-and-files/06-project-expense-report/main.py
    uv run chapters/ch06-text-and-files/06-project-expense-report/main.py my.csv out_folder
"""

import csv
import json
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

HERE = Path(__file__).parent
SAMPLE = HERE / "data" / "expenses.csv"


def load_expenses(path: Path) -> tuple[list[dict], list[str]]:
    """Return (good rows, error messages). Amounts become Decimal."""
    rows: list[dict] = []
    errors: list[str] = []
    with path.open(newline="", encoding="utf-8") as file:
        for line_no, row in enumerate(csv.DictReader(file), start=2):
            try:
                amount = Decimal(row["amount"])
            except InvalidOperation:
                errors.append(f"line {line_no}: bad amount {row['amount']!r}")
                continue
            row["amount"] = amount
            row["description"] = row["description"].strip() or "(no description)"
            rows.append(row)
    return rows, errors


def totals_by_category(rows: list[dict]) -> dict[str, Decimal]:
    totals: dict[str, Decimal] = {}
    for row in rows:
        totals[row["category"]] = (
            totals.get(row["category"], Decimal(0)) + row["amount"]
        )
    return dict(sorted(totals.items(), key=lambda item: item[1], reverse=True))


def text_report(totals: dict[str, Decimal], errors: list[str]) -> str:
    grand = sum(totals.values(), Decimal(0))
    lines = ["Spending by category", "-" * 38]
    for category, amount in totals.items():
        share = amount / grand * 100
        lines.append(
            f"{category:<12}{amount:>12,.2f}{share:>8.1f}%  {'#' * round(share / 5)}"
        )
    lines += ["-" * 38, f"{'Total':<12}{grand:>12,.2f}"]
    if errors:
        lines += ["", f"Skipped {len(errors)} bad row(s):", *[f"  {e}" for e in errors]]
    return "\n".join(lines)


def write_outputs(
    folder: Path, totals: dict[str, Decimal], report: str
) -> tuple[Path, Path]:
    folder.mkdir(parents=True, exist_ok=True)
    txt = folder / "report.txt"
    txt.write_text(report + "\n", encoding="utf-8")
    js = folder / "summary.json"
    js.write_text(
        json.dumps({k: str(v) for k, v in totals.items()}, indent=2), encoding="utf-8"
    )
    return txt, js


def main(argv: list[str]) -> None:
    source = Path(argv[1]) if len(argv) > 1 else SAMPLE
    out = Path(argv[2]) if len(argv) > 2 else HERE / "output"
    rows, errors = load_expenses(source)
    totals = totals_by_category(rows)
    report = text_report(totals, errors)
    print(report)
    for path in write_outputs(out, totals, report):
        print(
            "wrote",
            path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path,
        )


if __name__ == "__main__":
    main(sys.argv)
