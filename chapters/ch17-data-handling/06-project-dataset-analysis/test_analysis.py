import pandas as pd
import pytest
from analysis import (
    category_table,
    charts,
    city_table,
    load_customers,
    load_orders,
    monthly_revenue,
    problem_rates,
    repeat_customers,
    report_markdown,
    to_sqlite,
)


@pytest.fixture(scope="module")
def data():
    orders, clean = load_orders()
    return orders, clean, load_customers()


def test_cleaning_report(data):
    orders, clean, _ = data
    assert (clean.rows_in, clean.duplicates, clean.bad_values) == (2425, 25, 12)
    assert clean.rows_out == len(orders) == 2388
    assert orders["order_id"].is_unique
    assert (orders["quantity"] > 0).all() and (orders["unit_price"] > 0).all()
    assert orders["order_date"].dt.year.eq(2026).all()


def test_tiny_file_by_hand(tmp_path):
    csv = tmp_path / "o.csv"
    csv.write_text(
        "order_id,order_date,customer_id,category,product,quantity,unit_price,status\n"
        'O1,2026-01-05,C1,Books,B,2,"1,000",delivered\n'
        'O1,2026-01-05,C1,Books,B,2,"1,000",delivered\n'
        "O2,07/02/2026,C2,Home,H,1,500,delivered\n"
        "O3,2026-02-09,C2,Home,H,,500,delivered\n"
        "O4,2026-02-10,C2,Home,H,1,-1,cancelled\n"
    )
    orders, clean = load_orders(csv)
    assert (clean.duplicates, clean.bad_values, clean.rows_out) == (1, 2, 2)
    assert orders["revenue"].tolist() == [2000, 500]
    assert orders["order_date"].tolist() == [
        pd.Timestamp("2026-01-05"),
        pd.Timestamp("2026-02-07"),
    ]
    assert monthly_revenue(orders).to_dict() == {1: 2000, 2: 500}


def test_city_names_are_unified(data):
    _, _, customers = data
    assert set(customers["city"]) == {
        "Jaipur",
        "Mumbai",
        "Delhi",
        "Bengaluru",
        "Pune",
        "Kolkata",
        "Chennai",
        "Hyderabad",
    }


def test_tables_add_up(data, tmp_path):
    orders, _, customers = data
    monthly = monthly_revenue(orders)
    categories = category_table(orders)
    assert monthly.sum() == categories["revenue"].sum()
    assert categories["share_%"].sum() == pytest.approx(100, abs=0.2)
    conn = to_sqlite(orders, customers, tmp_path / "shop.db")
    assert city_table(conn)["revenue"].sum() == monthly.sum()
    conn.close()


def test_festive_season_shows_up(data):
    monthly = monthly_revenue(data[0])
    assert monthly.idxmax() in (10, 11)
    assert monthly[[10, 11]].sum() / monthly.sum() > 0.25


def test_problem_rates_and_repeat(data):
    assert problem_rates(data[0]).max().max() < 15
    repeat = repeat_customers(data[0])
    assert (
        0 < repeat["repeat_share_%"] <= 100 and repeat["top_10pc_revenue_share_%"] > 10
    )


def test_charts_and_report(data, tmp_path):
    orders, clean, customers = data
    monthly, categories = monthly_revenue(orders), category_table(orders)
    paths = charts(monthly, categories, tmp_path)
    assert all(p.stat().st_size > 10_000 for p in paths)
    conn = to_sqlite(orders, customers, tmp_path / "s.db")
    text = report_markdown(
        clean,
        monthly,
        categories,
        problem_rates(orders),
        city_table(conn),
        repeat_customers(orders),
    )
    conn.close()
    assert text.startswith("# Sales report, 2026") and "| Electronics |" in text
