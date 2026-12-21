"""Exercise 17.4: top products with a parameterised SQL query."""

import sqlite3


def top_products(
    conn: sqlite3.Connection, status: str = "delivered", limit: int = 5
) -> list[tuple[str, int, int]]:
    rows = conn.execute(
        """SELECT product, SUM(quantity) AS units, SUM(revenue) AS revenue
           FROM orders
           WHERE status = ?
           GROUP BY product
           ORDER BY revenue DESC
           LIMIT ?""",
        (status, limit),
    )
    return [(p, int(u), int(r)) for p, u, r in rows]
