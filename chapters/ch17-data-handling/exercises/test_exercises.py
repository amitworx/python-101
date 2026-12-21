import numpy as np
import pandas as pd
import pytest
from ex1_outliers import moving_average, outliers
from ex2_pivot import analysis, month_by_category
from ex3_polars_categories import category_table_polars, to_polars
from ex4_top_products import top_products
from ex5_new_customers import new_customers_by_month


@pytest.fixture(scope="module")
def orders():
    return analysis.load_orders()[0]


def test_moving_average_and_outliers():
    v = np.array([1.0, 2, 3, 4, 100])
    assert moving_average(v, 2).tolist() == [1.5, 2.5, 3.5, 52.0]
    assert outliers(np.array([10, 11, 9, 10, 10, 11, 9, 10, 60])).tolist() == [8]
    with pytest.raises(ValueError):
        moving_average(v, 9)


def test_pivot(orders):
    table = month_by_category(orders)
    assert table.loc["Total", "Total"] == analysis.monthly_revenue(orders).sum()
    assert list(table.index[:12]) == list(range(1, 13))


def test_polars_matches_pandas(orders):
    pl_table = category_table_polars(to_polars(orders))
    pd_table = analysis.category_table(orders)
    assert pl_table["category"].to_list() == pd_table.index.tolist()
    assert pl_table["revenue"].to_list() == pd_table["revenue"].tolist()


def test_top_products(orders, tmp_path):
    conn = analysis.to_sqlite(orders, analysis.load_customers(), tmp_path / "s.db")
    top = top_products(conn, limit=3)
    conn.close()
    delivered = orders[orders["status"] == "delivered"]
    expected = delivered.groupby("product")["revenue"].sum().nlargest(3)
    assert [t[0] for t in top] == expected.index.tolist()
    assert [t[2] for t in top] == expected.tolist()


def test_new_customers():
    df = pd.DataFrame(
        {
            "customer_id": ["a", "a", "b", "c"],
            "order_date": pd.to_datetime(
                ["2026-01-03", "2026-02-01", "2026-02-09", "2026-02-20"]
            ),
        }
    )
    assert new_customers_by_month(df).to_dict() == {1: 1, 2: 2}
