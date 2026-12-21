"""Chapter 13.2: a class that *almost* fits the protocol. mypy reports it.

uv run mypy --strict chapters/ch13-typing/02-protocols/mistakes.py
"""

from dataclasses import dataclass

from main import summarise


@dataclass
class TypoModel:
    name: str = "typo"

    def complete(
        self, prompt: str, temperature: float
    ) -> str:  # extra required argument
        return prompt


summarise(TypoModel(), "text")
