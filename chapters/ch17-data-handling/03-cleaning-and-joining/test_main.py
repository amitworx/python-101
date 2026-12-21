import pandas as pd
from main import clean_customers, clean_orders, join, load


def test_cleaning():
    raw, _ = load()
    clean, rejected = clean_orders(raw)
    assert clean["order_id"].tolist() == ["1001", "1002", "1004"]
    assert clean["amount"].tolist() == [1250.0, 499.0, 799.0]
    assert clean["order_date"].tolist() == [
        pd.Timestamp("2026-03-01"),
        pd.Timestamp("2026-03-02"),
        pd.Timestamp("2026-03-05"),
    ]
    assert set(clean["status"]) == {"delivered"}
    assert dict(zip(rejected["order_id"], rejected["reason"], strict=True)) == {
        "1003": "missing amount",
        "1005": "amount not positive",
        "1006": "bad date",
    }


def test_customers():
    _, raw = load()
    assert clean_customers(raw)["city"].tolist() == [
        "Jaipur",
        "Mumbai",
        "Bengaluru",
        "Delhi",
    ]


def test_left_join_keeps_unknown_customers():
    raw_o, raw_c = load()
    joined = join(clean_orders(raw_o)[0], clean_customers(raw_c))
    assert len(joined) == 3
    assert joined.loc[joined["customer_id"] == "C9", "_merge"].item() == "left_only"
