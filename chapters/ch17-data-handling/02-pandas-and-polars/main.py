"""Chapter 17.2: the same questions answered with pandas and with Polars.

Run it:
    uv run chapters/ch17-data-handling/02-pandas-and-polars/main.py
"""

from pathlib import Path

import pandas as pd
import polars as pl

CSV = Path(__file__).parent / "sales.csv"


def with_pandas() -> pd.DataFrame:
    df = pd.read_csv(CSV, parse_dates=["date"])
    df["revenue"] = df["units"] * df["price"]  # a new column from two others
    jaipur = df[df["city"] == "Jaipur"]  # filter rows
    print(jaipur[["date", "category", "revenue"]].to_string(index=False))
    summary = (
        df.groupby("city", as_index=False)
        .agg(orders=("revenue", "size"), revenue=("revenue", "sum"))
        .sort_values("revenue", ascending=False)
    )
    return summary


def with_polars() -> pl.DataFrame:
    df = pl.read_csv(CSV, try_parse_dates=True)
    df = df.with_columns(revenue=pl.col("units") * pl.col("price"))
    print(df.filter(pl.col("city") == "Jaipur").select("date", "category", "revenue"))
    summary = (
        df.group_by("city")
        .agg(orders=pl.len(), revenue=pl.col("revenue").sum())
        .sort("revenue", descending=True)
    )
    return summary


def lazy_polars() -> pl.DataFrame:
    """Lazy mode: describe the whole query, then let Polars optimise and run it."""
    query = (
        pl.scan_csv(CSV, try_parse_dates=True)
        .with_columns(revenue=pl.col("units") * pl.col("price"))
        .group_by(pl.col("date").dt.month().alias("month"), "category")
        .agg(pl.col("revenue").sum())
        .sort("month", "revenue", descending=[False, True])
    )
    return query.collect()


def main() -> None:
    print("pandas:")
    print(with_pandas().to_string(index=False))
    print("\nPolars:")
    print(with_polars())
    print("\nPolars, lazy, revenue by month and category:")
    print(lazy_polars())


if __name__ == "__main__":
    main()
