"""Chapter 17.6 mini project: analyse a year of orders from a small online shop.

Loads the messy CSV exports, cleans them, stores them in SQLite, answers business
questions, draws charts and writes a Markdown report.

Run it:
    uv run chapters/ch17-data-handling/06-project-dataset-analysis/analysis.py
"""

import sqlite3
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).parent
DATA = HERE / "data"
OUT = HERE / "output"
CITY_FIXES = {"Bangalore": "Bengaluru", "New Delhi": "Delhi"}


@dataclass
class CleanReport:
    rows_in: int
    duplicates: int
    bad_values: int
    rows_out: int


def load_customers(path: Path = DATA / "customers.csv") -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["signup_date"])
    df["city"] = df["city"].str.strip().str.title().replace(CITY_FIXES)
    return df


def load_orders(path: Path = DATA / "orders.csv") -> tuple[pd.DataFrame, CleanReport]:
    raw = pd.read_csv(path, dtype=str)
    df = raw.drop_duplicates()
    duplicates = len(raw) - len(df)
    df = df.assign(
        order_date=pd.to_datetime(
            df["order_date"], format="%Y-%m-%d", errors="coerce"
        ).fillna(pd.to_datetime(df["order_date"], format="%d/%m/%Y", errors="coerce")),
        quantity=pd.to_numeric(df["quantity"], errors="coerce"),
        unit_price=pd.to_numeric(
            df["unit_price"].str.replace(",", ""), errors="coerce"
        ),
    )
    valid = df["order_date"].notna() & (df["quantity"] > 0) & (df["unit_price"] > 0)
    clean = df[valid].astype({"quantity": "int64", "unit_price": "int64"})
    clean = clean.assign(revenue=clean["quantity"] * clean["unit_price"])
    report = CleanReport(len(raw), duplicates, int((~valid).sum()), len(clean))
    return clean.reset_index(drop=True), report


def to_sqlite(
    orders: pd.DataFrame, customers: pd.DataFrame, path: Path
) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    orders.assign(order_date=orders["order_date"].dt.strftime("%Y-%m-%d")).to_sql(
        "orders", conn, if_exists="replace", index=False
    )
    customers.assign(
        signup_date=customers["signup_date"].dt.strftime("%Y-%m-%d")
    ).to_sql("customers", conn, if_exists="replace", index=False)
    return conn


def monthly_revenue(orders: pd.DataFrame) -> pd.Series:
    delivered = orders[orders["status"] == "delivered"]
    return (
        delivered.groupby(delivered["order_date"].dt.month)["revenue"]
        .sum()
        .rename_axis("month")
    )


def category_table(orders: pd.DataFrame) -> pd.DataFrame:
    delivered = orders[orders["status"] == "delivered"]
    table = delivered.groupby("category").agg(
        orders=("order_id", "size"), revenue=("revenue", "sum")
    )
    table["share_%"] = (100 * table["revenue"] / table["revenue"].sum()).round(1)
    return table.sort_values("revenue", ascending=False)


def problem_rates(orders: pd.DataFrame) -> pd.DataFrame:
    """Share of orders cancelled or returned, by category."""
    rates = pd.crosstab(orders["category"], orders["status"], normalize="index") * 100
    return (
        rates[["cancelled", "returned"]]
        .round(1)
        .sort_values("returned", ascending=False)
    )


def city_table(conn: sqlite3.Connection) -> pd.DataFrame:
    return pd.read_sql(
        """SELECT c.city,
                  COUNT(DISTINCT o.customer_id) AS customers,
                  COUNT(*) AS orders,
                  SUM(o.revenue) AS revenue,
                  SUM(o.revenue) / COUNT(DISTINCT o.customer_id) AS revenue_per_customer
           FROM orders o JOIN customers c USING (customer_id)
           WHERE o.status = 'delivered'
           GROUP BY c.city
           ORDER BY revenue DESC""",
        conn,
    )


def repeat_customers(orders: pd.DataFrame) -> dict[str, float]:
    per_customer = (
        orders[orders["status"] == "delivered"]
        .groupby("customer_id")
        .agg(orders=("order_id", "size"), revenue=("revenue", "sum"))
    )
    top = per_customer.sort_values("revenue", ascending=False)
    top_10pc = top.head(max(1, len(top) // 10))
    return {
        "customers": len(per_customer),
        "repeat_share_%": round(float(100 * (per_customer["orders"] > 1).mean()), 1),
        "top_10pc_revenue_share_%": round(
            float(100 * top_10pc["revenue"].sum() / top["revenue"].sum()), 1
        ),
    }


def charts(monthly: pd.Series, categories: pd.DataFrame, folder: Path) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    months = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(
        [months[m - 1] for m in monthly.index],
        monthly.to_numpy() / 1000,
        color="#2563eb",
    )
    ax.set_title("Delivered revenue by month, 2026")
    ax.set_ylabel("₹ thousand")
    fig.tight_layout()
    monthly_png = folder / "monthly_revenue.png"
    fig.savefig(monthly_png, dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 3.5))
    bars = ax.barh(categories.index, categories["revenue"] / 1000, color="#2563eb")
    ax.bar_label(bars, labels=[f"{s}%" for s in categories["share_%"]], padding=3)
    ax.invert_yaxis()
    ax.margins(x=0.15)  # room for the labels
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlabel("₹ thousand")
    ax.set_title("Revenue by category")
    fig.tight_layout()
    category_png = folder / "categories.png"
    fig.savefig(category_png, dpi=150)
    plt.close(fig)
    return [monthly_png, category_png]


def report_markdown(
    clean: CleanReport,
    monthly: pd.Series,
    categories: pd.DataFrame,
    problems: pd.DataFrame,
    cities: pd.DataFrame,
    repeat: dict,
) -> str:
    names = [
        "",
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ]
    best, worst = monthly.idxmax(), monthly.idxmin()
    lines = [
        "# Sales report, 2026",
        "",
        f"Cleaned {clean.rows_in} rows: removed {clean.duplicates} duplicates and {clean.bad_values} rows with bad values, leaving {clean.rows_out}.",
        "",
        f"Delivered revenue: ₹{monthly.sum():,.0f}. Best month: {names[best]} (₹{monthly[best]:,.0f}); weakest: {names[worst]} (₹{monthly[worst]:,.0f}).",
        f"October and November together brought {100 * monthly[[10, 11]].sum() / monthly.sum():.0f}% of the year's revenue.",
        "",
        "## Categories",
        "",
        categories.to_markdown(),
        "",
        "## Cancellations and returns (% of orders)",
        "",
        problems.to_markdown(),
        "",
        "## Cities",
        "",
        cities.to_markdown(index=False),
        "",
        "## Customers",
        "",
        f"{repeat['customers']} customers bought something; {repeat['repeat_share_%']}% bought more than once. "
        f"The top 10% of customers brought {repeat['top_10pc_revenue_share_%']}% of revenue.",
        "",
        "![Monthly revenue](monthly_revenue.png)",
        "![Categories](categories.png)",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    customers = load_customers()
    orders, clean = load_orders()
    OUT.mkdir(exist_ok=True)
    conn = to_sqlite(orders, customers, OUT / "shop.db")
    monthly = monthly_revenue(orders)
    categories = category_table(orders)
    problems = problem_rates(orders)
    cities = city_table(conn)
    repeat = repeat_customers(orders)
    charts(monthly, categories, OUT)
    (OUT / "report.md").write_text(
        report_markdown(clean, monthly, categories, problems, cities, repeat),
        encoding="utf-8",
    )
    conn.close()

    print(clean)
    print(categories, "\n")
    print(problems, "\n")
    print(cities.to_string(index=False), "\n")
    print(repeat)
    print("\nWrote", OUT.name + "/report.md, charts and shop.db")


if __name__ == "__main__":
    main()
