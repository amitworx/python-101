"""Chapter 6.4: CSV and JSON files.

Run it:
    uv run chapters/ch06-text-and-files/04-csv-and-json/main.py
"""

import csv
import json
import tempfile
from pathlib import Path

DATA = Path(__file__).parent / "data" / "students.csv"


def read_students(path: Path) -> list[dict]:
    """Read a CSV into dictionaries; blank marks become None, others int."""
    students = []
    with path.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            for subject in ("maths", "science"):
                row[subject] = int(row[subject]) if row[subject] else None
            students.append(row)
    return students


def write_report(path: Path, students: list[dict]) -> None:
    """Write a new CSV with an average column."""
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["name", "average"])
        writer.writeheader()
        for s in students:
            marks = [m for m in (s["maths"], s["science"]) if m is not None]
            writer.writerow(
                {"name": s["name"], "average": round(sum(marks) / len(marks), 1)}
            )


def save_json(path: Path, data: object) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    students = read_students(DATA)
    for s in students:
        print(s)
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.csv"
        write_report(report, students)
        print(report.read_text(encoding="utf-8"))
        settings = {
            "theme": "dark",
            "languages": ["hi", "en"],
            "beta": True,
            "limit": None,
        }
        json_path = Path(tmp) / "settings.json"
        save_json(json_path, settings)
        print(json_path.read_text(encoding="utf-8"))
        print("loaded back equal?", load_json(json_path) == settings)
    print(json.dumps({"price": 1499.5, "in_stock": False}))


if __name__ == "__main__":
    main()
