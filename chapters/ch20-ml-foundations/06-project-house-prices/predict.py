"""Estimate a price with the saved model.

Run it (after house_model.py has saved the model):
    uv run chapters/ch20-ml-foundations/06-project-house-prices/predict.py --locality Mansarovar --area 1200 --bedrooms 2
"""

import argparse

import joblib
from house_model import MODEL, predict_one
from make_data import LOCALITIES


def main(argv: list[str] | None = None) -> str:
    parser = argparse.ArgumentParser(
        description="Estimate a Jaipur house price (₹ lakh)"
    )
    parser.add_argument("--locality", choices=list(LOCALITIES), required=True)
    parser.add_argument("--area", type=int, required=True, help="area in square feet")
    parser.add_argument("--bedrooms", type=int, required=True)
    parser.add_argument("--bathrooms", type=int, default=2)
    parser.add_argument("--age", type=float, default=5.0, help="age in years")
    parser.add_argument("--no-parking", action="store_true")
    args = parser.parse_args(argv)
    if not MODEL.exists():
        parser.error("no saved model: run house_model.py first")
    model = joblib.load(MODEL)
    price = predict_one(
        model,
        locality=args.locality,
        area_sqft=args.area,
        bedrooms=args.bedrooms,
        bathrooms=args.bathrooms,
        age_years=args.age,
        distance_km=LOCALITIES[args.locality][1],
        parking=not args.no_parking,
    )
    message = f"Estimated price: ₹{price:.0f} lakh (typical error about ±8%)"
    print(message)
    return message


if __name__ == "__main__":
    main()
