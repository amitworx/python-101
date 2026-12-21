"""Chapter 17.5: SQLite — a real SQL database in a single file, built into Python.

Run it:
    uv run chapters/ch17-data-handling/05-sqlite/main.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL,
    city  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS orders (
    id          INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    ordered_on  TEXT NOT NULL,              -- ISO dates sort correctly as text
    amount      REAL NOT NULL CHECK (amount > 0)
);
CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id);
"""


def connect(path: str | Path = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row  # rows behave like dictionaries
    conn.execute("PRAGMA foreign_keys = ON")  # SQLite needs this switched on
    conn.executescript(SCHEMA)
    return conn


def seed(conn: sqlite3.Connection) -> None:
    with conn:  # a transaction: commit if the block succeeds, roll back if it fails
        conn.executemany(
            "INSERT INTO customers (id, name, city) VALUES (?, ?, ?)",
            [
                (1, "Asha Rao", "Jaipur"),
                (2, "Ravi Kumar", "Mumbai"),
                (3, "Meera Iyer", "Jaipur"),
            ],
        )
        conn.executemany(
            "INSERT INTO orders (customer_id, ordered_on, amount) VALUES (?, ?, ?)",
            [
                (1, "2026-03-01", 1250),
                (1, "2026-03-15", 499),
                (2, "2026-03-02", 2499),
                (3, "2026-04-01", 799),
            ],
        )


def orders_for(conn: sqlite3.Connection, name: str) -> list[dict]:
    rows = conn.execute(
        """SELECT o.ordered_on, o.amount
           FROM orders o JOIN customers c ON c.id = o.customer_id
           WHERE c.name = ?            -- a placeholder: never paste values into SQL
           ORDER BY o.ordered_on""",
        (name,),
    ).fetchall()
    return [dict(r) for r in rows]


def unsafe_orders_for(conn: sqlite3.Connection, name: str) -> int:
    """DON'T DO THIS: building SQL with an f-string lets input rewrite the query."""
    sql = f"SELECT COUNT(*) FROM orders o JOIN customers c ON c.id = o.customer_id WHERE c.name = '{name}'"
    return conn.execute(sql).fetchone()[0]


def city_totals(conn: sqlite3.Connection) -> list[tuple[str, int, float]]:
    rows = conn.execute(
        """SELECT c.city, COUNT(*) AS orders, SUM(o.amount) AS revenue
           FROM orders o JOIN customers c ON c.id = o.customer_id
           GROUP BY c.city
           ORDER BY revenue DESC"""
    )
    return [tuple(r) for r in rows]


def add_order(
    conn: sqlite3.Connection, customer_id: int, day: str, amount: float
) -> int:
    with conn:
        cursor = conn.execute(
            "INSERT INTO orders (customer_id, ordered_on, amount) VALUES (?, ?, ?)",
            (customer_id, day, amount),
        )
    return cursor.lastrowid


def main() -> None:
    conn = connect()
    seed(conn)
    print(orders_for(conn, "Asha Rao"))
    print(city_totals(conn))
    print("safe query, sneaky input:  ", len(orders_for(conn, "x' OR '1'='1")))
    print("unsafe query, sneaky input:", unsafe_orders_for(conn, "x' OR '1'='1"))
    for bad in [(99, "2026-05-01", 100), (1, "2026-05-01", -5)]:
        try:
            add_order(conn, *bad)
        except sqlite3.IntegrityError as error:
            print("IntegrityError:", error)
    print(
        pd.read_sql(
            "SELECT city, COUNT(*) AS customers FROM customers GROUP BY city", conn
        )
    )


if __name__ == "__main__":
    main()
