"""Chapter 17.3: cleaning messy data and joining tables with pandas.

Run it:
    uv run chapters/ch17-data-handling/03-cleaning-and-joining/main.py
"""

from io import StringIO

import pandas as pd

ORDERS = """order_id,order_date,customer_id,amount,status
1001,2026-03-01,C1,"1,250.00",Delivered
1002,02/03/2026,C2,499,delivered
1002,02/03/2026,C2,499,delivered
1003,2026-03-04,C3,,delivered
1004,2026-03-05,C9,799,DELIVERED
1005,2026-03-05,C1,-50,cancelled
1006,not a date,C2,300,delivered
"""

CUSTOMERS = """customer_id,name,city
C1,Asha Rao,jaipur
C2,Ravi Kumar, Mumbai
C3,Meera Iyer,Bangalore
C4,Kabir Singh,Delhi
"""

CITY_FIXES = {"Bangalore": "Bengaluru", "Bombay": "Mumbai"}


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    orders = pd.read_csv(StringIO(ORDERS), dtype={"order_id": str})
    customers = pd.read_csv(StringIO(CUSTOMERS))
    return orders, customers


def clean_orders(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (clean, rejected) with a reason for every rejected row."""
    df = raw.drop_duplicates().copy()
    df["status"] = df["status"].str.strip().str.lower()
    df["amount"] = pd.to_numeric(df["amount"].str.replace(",", ""), errors="coerce")
    iso = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
    indian = pd.to_datetime(df["order_date"], format="%d/%m/%Y", errors="coerce")
    df["order_date"] = iso.fillna(indian)

    reasons = pd.Series("", index=df.index)
    reasons[df["amount"].isna()] += "missing amount; "
    reasons[df["amount"] <= 0] += "amount not positive; "
    reasons[df["order_date"].isna()] += "bad date; "
    rejected = df[reasons != ""].assign(reason=reasons.str.rstrip("; "))
    return df[reasons == ""], rejected


def clean_customers(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df["city"] = df["city"].str.strip().str.title().replace(CITY_FIXES)
    return df


def join(orders: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    # validate="many_to_one" checks that each order matches at most one customer
    return orders.merge(
        customers, on="customer_id", how="left", validate="many_to_one", indicator=True
    )


def main() -> None:
    raw_orders, raw_customers = load()
    print(raw_orders.dtypes.astype(str).to_dict())
    orders, rejected = clean_orders(raw_orders)
    print(f"{len(raw_orders)} rows -> {len(orders)} clean, {len(rejected)} rejected")
    print(rejected[["order_id", "reason"]].to_string(index=False))
    customers = clean_customers(raw_customers)
    joined = join(orders, customers)
    print(
        joined[
            ["order_id", "order_date", "amount", "name", "city", "_merge"]
        ].to_string(index=False)
    )
    print(
        "orders with no known customer:",
        joined.loc[joined["_merge"] == "left_only", "customer_id"].tolist(),
    )


if __name__ == "__main__":
    main()
