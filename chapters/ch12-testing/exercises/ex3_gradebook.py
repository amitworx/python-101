"""Exercise 12.3: a gradebook saved to CSV, tested with fixtures."""

import csv
from pathlib import Path


class Gradebook:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.scores: dict[str, list[int]] = {}
        if path.exists():
            with path.open(newline="", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    self.scores.setdefault(row["student"], []).append(int(row["score"]))

    def record(self, student: str, score: int) -> None:
        if not 0 <= score <= 100:
            raise ValueError("score must be 0 to 100")
        self.scores.setdefault(student, []).append(score)

    def average(self, student: str) -> float:
        marks = self.scores[student]
        return round(sum(marks) / len(marks), 1)

    def top(self) -> str:
        return max(self.scores, key=self.average)

    def save(self) -> None:
        with self.path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["student", "score"])
            for student, marks in self.scores.items():
                writer.writerows([student, m] for m in marks)
