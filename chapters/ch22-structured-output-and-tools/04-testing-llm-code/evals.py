"""Chapter 22.4: a tiny evaluation harness: how good are the answers, not just are they well-formed?

Tests check that your code is correct. Evals measure how well the model does the task, on
examples where you know the right answer. Run them on demand, not on every commit: with a real
model they cost money and the score can move a little from run to run.

    uv run chapters/ch22-structured-output-and-tools/04-testing-llm-code/evals.py
"""

import os
import time
from collections.abc import Callable
from dataclasses import dataclass, field

import anthropic
from reviews import Sentiment, summarise


@dataclass(frozen=True)
class Case:
    review: str
    expected: Sentiment


CASES = [
    Case("Arrived a day early and works perfectly. Five stars!", "positive"),
    Case("Stopped charging after two days. Waste of money.", "negative"),
    Case("Great sound, but the strap broke within a week.", "mixed"),
    Case("Not bad at all, honestly better than my last one.", "positive"),
    Case("The colour is lovely. Sadly it doesn't fit my phone.", "mixed"),
    Case("Customer support never replied to three emails.", "negative"),
    Case("I wouldn't say it's terrible.", "mixed"),
    Case("Battery lasts forever, setup was painless, no complaints.", "positive"),
]


@dataclass
class Report:
    total: int = 0
    correct: int = 0
    failures: list[tuple[Case, str]] = field(default_factory=list)
    seconds: float = 0.0

    @property
    def accuracy(self) -> float:
        return self.correct / self.total if self.total else 0.0

    def __str__(self) -> str:
        lines = [
            f"{self.correct}/{self.total} correct ({self.accuracy:.0%}) in {self.seconds:.1f} s"
        ]
        lines += [
            f"  expected {c.expected:<8} got {got:<8} {c.review}"
            for c, got in self.failures
        ]
        return "\n".join(lines)


def run_eval(classify: Callable[[str], str], cases: list[Case]) -> Report:
    report = Report()
    start = time.perf_counter()
    for case in cases:
        try:
            got = classify(case.review)
        except Exception as exc:  # an error counts as a wrong answer, not a crash
            got = f"error: {type(exc).__name__}"
        report.total += 1
        if got == case.expected:
            report.correct += 1
        else:
            report.failures.append((case, got))
    report.seconds = time.perf_counter() - start
    return report


POSITIVE = {
    "perfect",
    "great",
    "lovely",
    "better",
    "early",
    "forever",
    "painless",
    "five",
}
NEGATIVE = {"bad", "waste", "broke", "never", "stopped", "sadly", "terrible", "doesn't"}


def keyword_baseline(review: str) -> str:
    """A cheap rule-based classifier: the score any model has to beat."""
    words = {w.strip(".,!").lower() for w in review.split()}
    pos, neg = len(words & POSITIVE), len(words & NEGATIVE)
    if pos and neg:
        return "mixed"
    return "positive" if pos >= neg else "negative"


def main() -> None:
    print("Keyword baseline:")
    print(run_eval(keyword_baseline, CASES))
    if os.environ.get("ANTHROPIC_API_KEY"):
        client = anthropic.Anthropic()
        print("\nClaude:")
        print(
            run_eval(
                lambda review: summarise(client, review, "phone accessory").sentiment,
                CASES,
            )
        )


if __name__ == "__main__":
    main()
