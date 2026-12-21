"""Chapter 17.4: charts with matplotlib, saved as image files.

Run it:
    uv run chapters/ch17-data-handling/04-plotting/main.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to files, no window needed (works on servers and in CI)
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

OUT = Path(__file__).parent / "output"
MONTHS = [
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
REVENUE = [
    182,
    175,
    201,
    190,
    205,
    214,
    198,
    220,
    236,
    318,
    342,
    260,
]  # thousand rupees


def line_chart(path: Path) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(MONTHS, REVENUE, marker="o", color="#2563eb")
    ax.set_title("Monthly revenue, 2026")
    ax.set_ylabel("Revenue (₹ thousand)")
    ax.annotate(
        "festive season",
        xy=(10, 342),
        xytext=(6.5, 330),
        arrowprops={"arrowstyle": "->"},
    )
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    return fig


def bar_chart(path: Path) -> plt.Figure:
    categories = {"Electronics": 1240, "Clothing": 690, "Home": 520, "Books": 290}
    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.barh(list(categories), list(categories.values()), color="#2563eb")
    ax.bar_label(bars, fmt="%d")
    ax.invert_yaxis()  # biggest at the top
    ax.set_xlabel("Revenue (₹ thousand)")
    ax.set_title("Revenue by category")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    return fig


def histogram(path: Path, seed: int = 3) -> plt.Figure:
    rng = np.random.default_rng(seed)
    order_values = rng.lognormal(mean=6.6, sigma=0.6, size=2000)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(order_values, bins=40, color="#2563eb", alpha=0.85)
    ax.axvline(
        np.median(order_values),
        color="black",
        linestyle="--",
        label=f"median ₹{np.median(order_values):,.0f}",
    )
    ax.set_xlabel("Order value (₹)")
    ax.set_ylabel("Number of orders")
    ax.set_title("Most orders are small; a few are large")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    return fig


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name, make in [
        ("revenue.png", line_chart),
        ("categories.png", bar_chart),
        ("order_values.png", histogram),
    ]:
        fig = make(OUT / name)
        plt.close(fig)  # free the memory
        print(
            "saved",
            (OUT / name).relative_to(Path.cwd())
            if OUT.is_relative_to(Path.cwd())
            else OUT / name,
        )


if __name__ == "__main__":
    main()
