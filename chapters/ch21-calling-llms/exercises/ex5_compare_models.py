"""Exercise 21.5: run the same prompts through several models and compare."""

import time
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Result:
    model: str
    prompt: str
    answer: str
    seconds: float
    output_tokens: int


def compare(
    models: dict[str, Callable[[str], tuple[str, int]]],
    prompts: list[str],
    clock: Callable[[], float] = time.perf_counter,
) -> list[Result]:
    """Each model is a function prompt -> (answer, output tokens)."""
    results = []
    for prompt in prompts:
        for name, ask in models.items():
            start = clock()
            answer, tokens = ask(prompt)
            results.append(Result(name, prompt, answer, clock() - start, tokens))
    return results


def table(results: list[Result]) -> str:
    lines = [f"{'model':<12}{'avg s':>8}{'avg tokens':>12}"]
    for name in dict.fromkeys(r.model for r in results):
        mine = [r for r in results if r.model == name]
        lines.append(
            f"{name:<12}{sum(r.seconds for r in mine) / len(mine):>8.2f}{sum(r.output_tokens for r in mine) / len(mine):>12.1f}"
        )
    return "\n".join(lines)
