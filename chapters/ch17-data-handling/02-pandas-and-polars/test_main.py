from main import lazy_polars, with_pandas, with_polars

EXPECTED = {
    "Mumbai": 8895,
    "Jaipur": 5693,
    "Delhi": 2941,
}  # worked out by hand from sales.csv


def test_both_libraries_agree(capsys):
    pandas_result = dict(
        zip(with_pandas()["city"], with_pandas()["revenue"], strict=True)
    )
    polars_result = dict(with_polars().select("city", "revenue").iter_rows())
    assert pandas_result == polars_result == EXPECTED
    assert list(pandas_result) == ["Mumbai", "Jaipur", "Delhi"]


def test_lazy_by_month():
    rows = lazy_polars().rows()
    assert rows[0] == (1, "Electronics", 4097)
    assert sum(r[2] for r in rows) == sum(EXPECTED.values())
