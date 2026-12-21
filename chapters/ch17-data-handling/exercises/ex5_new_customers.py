"""Exercise 17.5: how many *new* customers placed their first order each month?"""

import pandas as pd


def new_customers_by_month(orders: pd.DataFrame) -> pd.Series:
    first = orders.groupby("customer_id")["order_date"].min()
    return (
        first.dt.month.value_counts()
        .sort_index()
        .rename_axis("month")
        .rename("new_customers")
    )
