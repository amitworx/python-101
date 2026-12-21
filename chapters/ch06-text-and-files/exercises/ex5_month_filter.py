"""Exercise 6.5: the expense report for one month only (YYYY-MM)."""

import importlib.util
from pathlib import Path

_path = Path(__file__).parents[1] / "06-project-expense-report" / "main.py"
_spec = importlib.util.spec_from_file_location("expense_report", _path)
expense_report = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(expense_report)


def rows_for_month(rows: list[dict], month: str) -> list[dict]:
    return [row for row in rows if row["date"].startswith(month + "-")]


if __name__ == "__main__":
    rows, errors = expense_report.load_expenses(expense_report.SAMPLE)
    totals = expense_report.totals_by_category(rows_for_month(rows, "2027-01"))
    print(expense_report.text_report(totals, errors))
