"""Generate the (synthetic) dataset for the Chapter 17 project.

The data is invented, but shaped like a real export from a small online shop,
including the mess: duplicate rows, blank cells, mixed date formats, prices with
commas, inconsistent city names and a few impossible values.

    uv run chapters/ch17-data-handling/06-project-dataset-analysis/make_data.py
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).parent
CITIES = [
    "Jaipur",
    "Mumbai",
    "Delhi",
    "Bengaluru",
    "Pune",
    "Kolkata",
    "Chennai",
    "Hyderabad",
]
MESSY_CITY = {
    "Bengaluru": ["Bangalore", "bengaluru "],
    "Delhi": ["New Delhi", "DELHI"],
    "Mumbai": ["mumbai"],
}
PRODUCTS = {
    "Books": [("Python 101", 499), ("Data Science Basics", 699), ("Notebook A5", 149)],
    "Electronics": [("Wireless Mouse", 799), ("USB-C Hub", 1899), ("Headphones", 2499)],
    "Home": [("Steel Bottle", 549), ("Desk Lamp", 1299), ("Cushion Cover", 349)],
    "Clothing": [("Cotton Kurta", 999), ("Running Shoes", 2999), ("Cap", 299)],
}


def make(seed: int = 2027, customers: int = 300, orders: int = 2400) -> None:
    rng = random.Random(seed)
    first = [
        "Asha",
        "Ravi",
        "Meera",
        "Kabir",
        "Zoya",
        "Arjun",
        "Priya",
        "Vikram",
        "Neha",
        "Rahul",
        "Isha",
        "Dev",
    ]
    last = [
        "Sharma",
        "Rao",
        "Khan",
        "Singh",
        "Mehta",
        "Iyer",
        "Das",
        "Patel",
        "Gupta",
        "Nair",
    ]
    with (HERE / "data" / "customers.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["customer_id", "name", "city", "signup_date"])
        for cid in range(1, customers + 1):
            city = rng.choice(CITIES)
            if city in MESSY_CITY and rng.random() < 0.3:
                city = rng.choice(MESSY_CITY[city])
            signup = date(2025, 1, 1) + timedelta(days=rng.randint(0, 600))
            w.writerow(
                [
                    f"C{cid:04d}",
                    f"{rng.choice(first)} {rng.choice(last)}",
                    city,
                    signup.isoformat(),
                ]
            )

    rows = []
    for oid in range(1, orders + 1):
        day = date(2026, 1, 1) + timedelta(days=rng.randint(0, 364))
        if rng.random() < 0.2:  # a festive-season bump in October and November
            day = date(2026, rng.choice([10, 11]), rng.randint(1, 30))
        category = rng.choice(list(PRODUCTS))
        product, price = rng.choice(PRODUCTS[category])
        qty = rng.choices([1, 2, 3, 4], weights=[70, 20, 7, 3])[0]
        cid = (
            f"C{min(customers, int(rng.paretovariate(1.3))):04d}"
            if rng.random() < 0.4
            else f"C{rng.randint(1, customers):04d}"
        )
        when = day.isoformat() if rng.random() > 0.1 else day.strftime("%d/%m/%Y")
        price_text = f"{price:,}" if rng.random() < 0.15 else str(price)
        status = rng.choices(
            ["delivered", "cancelled", "returned"], weights=[88, 8, 4]
        )[0]
        rows.append(
            [f"O{oid:05d}", when, cid, category, product, qty, price_text, status]
        )
    for _ in range(25):  # duplicated rows from a double export
        rows.append(list(rng.choice(rows)))
    for row in rng.sample(rows, 12):  # blanks and impossible values
        row[rng.choice([5, 6])] = rng.choice(["", "-1", "0"])
    rng.shuffle(rows)
    with (HERE / "data" / "orders.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "order_id",
                "order_date",
                "customer_id",
                "category",
                "product",
                "quantity",
                "unit_price",
                "status",
            ]
        )
        w.writerows(rows)


if __name__ == "__main__":
    make()
    print("wrote data/customers.csv and data/orders.csv")
