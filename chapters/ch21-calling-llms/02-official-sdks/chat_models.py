"""Chapter 21.2: one small interface, several providers.

Your application talks to ChatModel; each class adapts one provider's official SDK.
"""

from dataclasses import dataclass, field
from typing import Literal, Protocol, TypedDict

import anthropic
import openai


class Message(TypedDict):
    role: Literal["user", "assistant"]
    content: str


@dataclass(frozen=True)
class Reply:
    text: str
    model: str
    input_tokens: int
    output_tokens: int
    stop_reason: str


class ChatModel(Protocol):
    def send(self, messages: list[Message], *, system: str = "") -> Reply: ...


class ClaudeChat:
    """Anthropic's Messages API through the official `anthropic` SDK."""

    def __init__(
        self,
        client: anthropic.Anthropic | None = None,
        model: str = "claude-opus-5-6",
        max_tokens: int = 4096,
    ) -> None:
        # finds ANTHROPIC_API_KEY (or an `ant auth login` profile)
        self.client = client or anthropic.Anthropic()
        self.model = model
        self.max_tokens = max_tokens

    def send(self, messages: list[Message], *, system: str = "") -> Reply:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system or anthropic.omit,
            messages=list(messages),
        )
        text = "".join(block.text for block in response.content if block.type == "text")
        return Reply(
            text,
            response.model,
            response.usage.input_tokens,
            response.usage.output_tokens,
            str(response.stop_reason),
        )


class OpenAIChat:
    """OpenAI's Responses API through the official `openai` SDK."""

    def __init__(
        self, client: openai.OpenAI | None = None, model: str = "gpt-6.3-astra"
    ) -> None:
        self.client = client or openai.OpenAI()  # finds OPENAI_API_KEY
        self.model = model

    def send(self, messages: list[Message], *, system: str = "") -> Reply:
        response = self.client.responses.create(
            model=self.model,
            instructions=system or openai.omit,
            input=[{"role": m["role"], "content": m["content"]} for m in messages],
        )
        usage = response.usage
        return Reply(
            response.output_text,
            response.model,
            usage.input_tokens if usage else 0,
            usage.output_tokens if usage else 0,
            str(response.status),
        )


@dataclass
class EchoChat:
    """A fake model for tests and for running without a key."""

    prefix: str = "Echo"
    calls: list[list[Message]] = field(default_factory=list)

    def send(self, messages: list[Message], *, system: str = "") -> Reply:
        self.calls.append(list(messages))
        last = messages[-1]["content"]
        return Reply(
            f"{self.prefix}: {last}",
            "echo",
            len(str(messages)) // 4,
            len(last) // 4 + 2,
            "end_turn",
        )


@dataclass
class Conversation:
    """Keeps the history, because the API doesn't."""

    model: ChatModel
    system: str = ""
    history: list[Message] = field(default_factory=list)

    def ask(self, text: str) -> str:
        self.history.append({"role": "user", "content": text})
        reply = self.model.send(self.history, system=self.system)
        self.history.append({"role": "assistant", "content": reply.text})
        return reply.text
