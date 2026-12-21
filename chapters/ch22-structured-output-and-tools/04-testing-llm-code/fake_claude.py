"""A reusable fake Claude API for tests: real SDK, scripted HTTP replies, no network, no cost."""

import json
from dataclasses import dataclass, field
from typing import Any

import anthropic
import httpx2

FAKE_KEY = "sk-ant-" + "a1B2" * 10  # built at run time so secret scanners don't flag it


def message(
    content: list[dict[str, Any]], stop_reason: str = "end_turn", **usage: int
) -> dict[str, Any]:
    """The JSON body of a Messages API reply."""
    return {
        "id": "msg_test",
        "type": "message",
        "role": "assistant",
        "model": "claude-opus-5-5",
        "content": content,
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": 10, "output_tokens": 10} | usage,
    }


def text(reply: str, stop_reason: str = "end_turn") -> dict[str, Any]:
    return message([{"type": "text", "text": reply}], stop_reason)


def json_reply(data: dict[str, Any]) -> dict[str, Any]:
    return text(json.dumps(data))


def tool_use(
    name: str, args: dict[str, Any], id_: str = "toolu_test"
) -> dict[str, Any]:
    return message(
        [{"type": "tool_use", "id": id_, "name": name, "input": args}], "tool_use"
    )


def refusal() -> dict[str, Any]:
    return message([], "refusal")


@dataclass
class HTTPError:
    """Script an error reply, such as HTTPError(429) for a rate limit."""

    status: int
    headers: dict[str, str] = field(default_factory=dict)


@dataclass
class FakeClaude:
    """Replies to each request with the next scripted reply, and remembers every request."""

    replies: list[dict[str, Any] | HTTPError]
    requests: list[dict[str, Any]] = field(default_factory=list)

    def handle(self, request: httpx2.Request) -> httpx2.Response:
        if len(self.requests) >= len(self.replies):
            raise AssertionError(
                f"Unexpected request #{len(self.requests) + 1}: the script has run out"
            )
        self.requests.append(json.loads(request.content))
        reply = self.replies[len(self.requests) - 1]
        if isinstance(reply, HTTPError):
            error = {
                "type": "error",
                "error": {"type": "api_error", "message": "scripted"},
            }
            return httpx2.Response(reply.status, json=error, headers=reply.headers)
        return httpx2.Response(200, json=reply)

    def client(self, max_retries: int = 0) -> anthropic.Anthropic:
        return anthropic.Anthropic(
            api_key=FAKE_KEY,
            base_url="https://api.anthropic.com",
            max_retries=max_retries,
            http_client=anthropic.DefaultHttpxClient(
                transport=httpx2.MockTransport(self.handle)
            ),
        )

    @property
    def last(self) -> dict[str, Any]:
        return self.requests[-1]
