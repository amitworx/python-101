import json
from decimal import Decimal
from pathlib import Path

import anthropic
import httpx2
import pytest
from llm_calls import Answer, Budget, DiskCache, LLMError, ask, ask_with_fallback, cost

FAKE_KEY = "sk-ant-" + "a1B2" * 10


def message(
    text: str = "ok", stop_reason: str = "end_turn", usage: dict | None = None
) -> dict:
    return {
        "id": "msg_1",
        "type": "message",
        "role": "assistant",
        "model": "claude-opus-5-5",
        "content": [{"type": "text", "text": text}],
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": usage or {"input_tokens": 10, "output_tokens": 2},
    }


def error(
    status: int, kind: str, msg: str, headers: dict | None = None
) -> httpx2.Response:
    return httpx2.Response(
        status,
        headers=headers or {},
        json={"type": "error", "error": {"type": kind, "message": msg}},
    )


def client_for(
    *responses: httpx2.Response, max_retries: int = 0
) -> tuple[anthropic.Anthropic, list[httpx2.Request]]:
    queue = list(responses)
    seen: list[httpx2.Request] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.append(request)
        return queue.pop(0)

    client = anthropic.Anthropic(
        api_key=FAKE_KEY,
        base_url="https://api.anthropic.com",
        max_retries=max_retries,
        http_client=anthropic.DefaultHttpxClient(
            transport=httpx2.MockTransport(handler)
        ),
    )
    return client, seen


def test_success() -> None:
    client, _ = client_for(httpx2.Response(200, json=message("Namaste")))
    answer = ask(client, "hi")
    assert (answer.text, answer.truncated) == ("Namaste", False)


def test_sdk_retries_rate_limits_by_itself() -> None:
    client, seen = client_for(
        error(429, "rate_limit_error", "slow down", {"retry-after-ms": "1"}),
        error(529, "overloaded_error", "busy", {"retry-after-ms": "1"}),
        httpx2.Response(200, json=message("finally")),
        max_retries=3,
    )
    assert ask(client, "hi").text == "finally"
    assert len(seen) == 3


def test_rate_limit_after_retries_becomes_llm_error() -> None:
    client, seen = client_for(
        *[error(429, "rate_limit_error", "slow down", {"retry-after-ms": "1"})] * 3,
        max_retries=2,
    )
    with pytest.raises(LLMError, match="Rate limit"):
        ask(client, "hi")
    assert len(seen) == 3  # the first try plus two retries


@pytest.mark.parametrize(
    ("response", "words"),
    [
        (error(401, "authentication_error", "invalid x-api-key"), "API key"),
        (
            error(400, "invalid_request_error", "max_tokens: too large"),
            "max_tokens: too large",
        ),
        (error(500, "api_error", "oops"), "(500)"),
    ],
)
def test_errors_are_explained(response: httpx2.Response, words: str) -> None:
    client, _ = client_for(response)
    with pytest.raises(LLMError, match=words.replace("(", r"\(").replace(")", r"\)")):
        ask(client, "hi")


def test_connection_error() -> None:
    def broken(request: httpx2.Request) -> httpx2.Response:
        raise httpx2.ConnectError("no route to host")

    client = anthropic.Anthropic(
        api_key=FAKE_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(
            transport=httpx2.MockTransport(broken)
        ),
    )
    with pytest.raises(LLMError, match="Couldn't reach"):
        ask(client, "hi")


def test_truncation_and_refusal() -> None:
    client, _ = client_for(
        httpx2.Response(200, json=message("half an ans", "max_tokens"))
    )
    assert ask(client, "hi").truncated
    client, _ = client_for(httpx2.Response(200, json=message("", "refusal")))
    with pytest.raises(LLMError, match="declined"):
        ask(client, "hi")


def test_cost_by_hand() -> None:
    # 1,000 input x $4 + 500 output x $20 + 10,000 cached x $0.20, per million
    answer = Answer("", 1_000, 500, 10_000, False)
    assert cost(answer) == Decimal("0.016")
    assert cost(answer, "claude-sonnet-5-5") == Decimal("0.008")


def test_budget() -> None:
    budget = Budget(Decimal("0.03"))
    for _ in range(2):
        budget.check()
        budget.record(Answer("", 1_000, 500, 0, False))  # $0.014 each
    budget.check()  # $0.028 spent: still under
    budget.record(Answer("", 1_000, 500, 0, False))
    with pytest.raises(LLMError, match="Budget"):
        budget.check()


def test_disk_cache(tmp_path: Path) -> None:
    client, seen = client_for(httpx2.Response(200, json=message("cached answer")))
    cache = DiskCache(tmp_path)
    first = cache.get_or_ask(client, "What is GST?")
    second = cache.get_or_ask(client, "What is GST?")
    assert first == second
    assert len(seen) == 1
    assert (cache.hits, cache.misses) == (1, 1)


def test_fallback_request_shape() -> None:
    client, seen = client_for(httpx2.Response(200, json=message("hello")))
    assert ask_with_fallback(client, "hi") == "hello"
    body = json.loads(seen[0].content)
    assert body["fallbacks"] == "default"
    assert "server-side-fallback-2026-07-01" in seen[0].headers["anthropic-beta"]
