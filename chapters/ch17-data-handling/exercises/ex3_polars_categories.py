"""Exercise 17.3: the project's category table, rewritten with Polars."""

import importlib.util
from pathlib import Path

import pandas as pd
import polars as pl

_path = Path(__file__).parents[1] / "06-project-dataset-analysis" / "analysis.py"
_spec = importlib.util.spec_from_file_location("ch17_analysis_pl", _path)
analysis = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(analysis)


def to_polars(df: pd.DataFrame) -> pl.DataFrame:
    """pandas 3 text columns aren't NumPy-backed, so pl.from_pandas() would need pyarrow.
    Building from plain lists works for small tables without it."""
    return pl.DataFrame({name: df[name].tolist() for name in df.columns})


def category_table_polars(orders: pl.DataFrame) -> pl.DataFrame:
    return (
        orders.filter(pl.col("status") == "delivered")
        .group_by("category")
        .agg(orders=pl.len(), revenue=pl.col("revenue").sum())
        .with_columns(
            share=(100 * pl.col("revenue") / pl.col("revenue").sum()).round(1)
        )
        .sort("revenue", descending=True)
    )


if __name__ == "__main__":
    pandas_orders, _ = analysis.load_orders()
    print(category_table_polars(to_polars(pandas_orders)))
