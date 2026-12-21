import sqlite3

import pytest
from main import add_order, city_totals, connect, orders_for, seed, unsafe_orders_for


@pytest.fixture
def conn():
    c = connect()
    seed(c)
    yield c
    c.close()


def test_queries(conn):
    assert orders_for(conn, "Asha Rao") == [
        {"ordered_on": "2026-03-01", "amount": 1250.0},
        {"ordered_on": "2026-03-15", "amount": 499.0},
    ]
    assert city_totals(conn) == [("Jaipur", 3, 2548.0), ("Mumbai", 1, 2499.0)]


def test_injection(conn):
    assert orders_for(conn, "x' OR '1'='1") == []
    assert unsafe_orders_for(conn, "x' OR '1'='1") == 4  # every order leaked


def test_constraints_and_rollback(conn):
    with pytest.raises(sqlite3.IntegrityError):
        add_order(conn, 99, "2026-05-01", 10)
    with pytest.raises(sqlite3.IntegrityError):
        add_order(conn, 1, "2026-05-01", 0)
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 4


def test_file_database(tmp_path):
    path = tmp_path / "shop.db"
    c = connect(path)
    seed(c)
    c.close()
    assert len(orders_for(connect(path), "Ravi Kumar")) == 1
