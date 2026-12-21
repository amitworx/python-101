"""Exercise 17.2: a month-by-category pivot table of delivered revenue."""

import importlib.util
from pathlib import Path

import pandas as pd

_path = Path(__file__).parents[1] / "06-project-dataset-analysis" / "analysis.py"
_spec = importlib.util.spec_from_file_location("ch17_analysis", _path)
analysis = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(analysis)


def month_by_category(orders: pd.DataFrame) -> pd.DataFrame:
    delivered = orders[orders["status"] == "delivered"]
    delivered = delivered.assign(month=delivered["order_date"].dt.month)
    return delivered.pivot_table(
        index="month",
        columns="category",
        values="revenue",
        aggfunc="sum",
        fill_value=0,
        margins=True,  # adds a Total row and column
        margins_name="Total",
    )


if __name__ == "__main__":
    orders, _ = analysis.load_orders()
    print((month_by_category(orders) / 1000).round(0).astype(int))
