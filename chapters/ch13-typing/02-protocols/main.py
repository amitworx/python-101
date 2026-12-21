"""Chapter 13.2: protocols — "anything with these methods" (structural typing).

Run it:
    uv run chapters/ch13-typing/02-protocols/main.py
"""

from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable


@runtime_checkable
class ChatModel(Protocol):
    """Anything that can answer a prompt. No base class needed — just the method."""

    name: str

    def complete(self, prompt: str) -> str: ...


@dataclass
class EchoModel:
    """A fake model for tests and demos. Note: it does NOT inherit from ChatModel."""

    name: str = "echo"

    def complete(self, prompt: str) -> str:
        return f"You said: {prompt}"


@dataclass
class ScriptedModel:
    """Returns pre-written answers in order — how Chapter 22 tests LLM code."""

    answers: list[str]
    name: str = "scripted"
    prompts: list[str] = field(default_factory=list)

    def complete(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self.answers.pop(0)


def summarise(model: ChatModel, text: str) -> str:
    """Works with any ChatModel: a real API client (Chapter 21), a local model (Chapter 24), or a fake."""
    reply = model.complete(f"Summarise in one line:\n{text}")
    return f"[{model.name}] {reply.strip()}"


class SupportsClose(Protocol):
    def close(self) -> None: ...


def close_all(things: Iterable[SupportsClose]) -> int:
    count = 0
    for thing in things:
        thing.close()
        count += 1
    return count


def main() -> None:
    print(summarise(EchoModel(), "Python is a language."))
    scripted = ScriptedModel(answers=["Python is popular for AI."])
    print(summarise(scripted, "A long article..."))
    print(scripted.prompts)
    print(isinstance(EchoModel(), ChatModel), isinstance("text", ChatModel))

    import io

    print(close_all([io.StringIO(), io.BytesIO()]), "things closed")


if __name__ == "__main__":
    main()
