"""Exercise 6.3: convert any CSV file into a JSON list of objects."""

import csv
import json
from pathlib import Path


def csv_to_json(source: Path, target: Path) -> int:
    with source.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    target.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    return len(rows)
