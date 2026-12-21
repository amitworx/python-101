"""Generate a synthetic but realistic dataset of house sales in Jaipur.

The prices follow rules (bigger, newer, more central and better localities cost
more) plus noise; the model has to discover the rules from the data alone.

Run it:
    uv run chapters/ch20-ml-foundations/06-project-house-prices/make_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).parent / "data" / "houses.csv"

# locality: (price per sq ft in rupees, distance from the city centre in km)
LOCALITIES = {
    "C-Scheme": (11_500, 1.5),
    "Malviya Nagar": (7_800, 6.0),
    "Vaishali Nagar": (7_200, 9.0),
    "Mansarovar": (6_300, 10.0),
    "Jagatpura": (5_200, 13.0),
    "Sanganer": (4_600, 15.0),
}


def make(n: int = 2_000, seed: int = 2027) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    names = list(LOCALITIES)
    locality = rng.choice(names, size=n, p=[0.08, 0.2, 0.22, 0.25, 0.15, 0.1])
    rate = np.array([LOCALITIES[loc][0] for loc in locality], dtype=float)
    distance = np.array([LOCALITIES[loc][1] for loc in locality]) + rng.normal(
        0, 1.2, n
    )
    bedrooms = rng.choice([1, 2, 3, 4, 5], size=n, p=[0.08, 0.32, 0.38, 0.17, 0.05])
    area = np.round(bedrooms * 420 + rng.normal(250, 160, n)).clip(350, None)
    bathrooms = np.minimum(
        bedrooms, rng.choice([1, 2, 3, 4], size=n, p=[0.2, 0.45, 0.25, 0.1])
    )
    age = rng.gamma(2.0, 5.0, n).round()
    parking = rng.random(n) < 0.7

    price = (
        area
        * rate
        * (1 - 0.012 * np.minimum(age, 30))  # older homes lose value, up to a point
        * np.where(parking, 1.06, 1.0)
        * (1 + 0.03 * (bathrooms - 1))
        * (1 - 0.01 * np.clip(distance - LOCALITIES["C-Scheme"][1], 0, None) / 3)
    )
    price *= rng.lognormal(0, 0.08, n)  # every sale is a bit different
    df = pd.DataFrame(
        {
            "locality": locality,
            "area_sqft": area.astype(int),
            "bedrooms": bedrooms,
            "bathrooms": bathrooms,
            "age_years": age,
            "distance_km": distance.round(1).clip(0.5, None),
            "parking": parking,
            "price_lakh": (price / 100_000).round(2),  # 1 lakh = 100,000 rupees
        }
    )
    missing = rng.random(n) < 0.03  # 3% of ages weren't recorded
    df.loc[missing, "age_years"] = np.nan
    return df


if __name__ == "__main__":
    DATA.parent.mkdir(exist_ok=True)
    df = make()
    df.to_csv(DATA, index=False)
    print(f"wrote {len(df)} rows to {DATA.name}")
    print(df.head().to_string(index=False))
    print(df["price_lakh"].describe().round(1).to_dict())
