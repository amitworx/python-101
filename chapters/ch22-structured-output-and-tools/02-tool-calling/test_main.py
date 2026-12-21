import json
from datetime import date

import anthropic
import httpx2
import pytest
from main import TOOLS, ask_with_tools, convert_currency, days_until, run_tool

FAKE_KEY = "sk-ant-" + "a1B2" * 10


def message(content: list[dict], stop_reason: str) -> dict:
    return {
        "id": "msg_1",
        "type": "message",
        "role": "assistant",
        "model": "claude-opus-5-5",
        "content": content,
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": 50, "output_tokens": 20},
    }


def scripted_client(replies: list[dict], requests: list[dict]) -> anthropic.Anthropic:
    """Each request gets the next scripted reply; every request body is recorded."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        requests.append(json.loads(request.content))
        return httpx2.Response(200, json=replies[len(requests) - 1])

    return anthropic.Anthropic(
        api_key=FAKE_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(
            transport=httpx2.MockTransport(handler)
        ),
    )


def test_convert_currency_by_hand() -> None:
    assert convert_currency(250, "usd", "INR") == "250 USD = 21625.00 INR"
    # 1000 / 94.20
    assert convert_currency(1000, "INR", "EUR") == "1000 INR = 10.62 EUR"


def test_days_until_with_a_fixed_today() -> None:
    assert (
        days_until("2027-03-01", today=date(2026, 12, 21))
        == "70 days from 2026-12-21 to 2027-03-01"
    )


@pytest.mark.parametrize(
    ("name", "args", "expected"),
    [
        (
            "convert_currency",
            {"amount": 1, "from_currency": "JPY", "to_currency": "INR"},
            "Unknown currency JPY",
        ),
        ("days_until", {"day": "next Friday"}, "not a date"),
        ("days_until", {"when": "2027-01-01"}, "Bad arguments"),
        ("delete_everything", {}, "no tool called"),
    ],
)
def test_run_tool_reports_errors_instead_of_raising(
    name: str, args: dict, expected: str
) -> None:
    text, is_error = run_tool(name, args)
    assert is_error and expected in text


def test_tool_schemas_are_strict() -> None:
    for tool in TOOLS:
        assert tool["strict"] is True
        assert tool["input_schema"]["additionalProperties"] is False


def test_ask_with_tools_runs_both_calls_and_sends_results_back() -> None:
    requests: list[dict] = []
    tool_turn = message(
        [
            {"type": "text", "text": "Let me check."},
            {
                "type": "tool_use",
                "id": "toolu_a",
                "name": "convert_currency",
                "input": {"amount": 250, "from_currency": "USD", "to_currency": "INR"},
            },
            {
                "type": "tool_use",
                "id": "toolu_b",
                "name": "days_until",
                "input": {"day": "not-a-date"},
            },
        ],
        "tool_use",
    )
    final = message([{"type": "text", "text": "It's ₹21,625.00."}], "end_turn")
    client = scripted_client([tool_turn, final], requests)

    assert ask_with_tools(client, "How much?") == "It's ₹21,625.00."
    assert len(requests) == 2
    second = requests[1]["messages"]
    assert [m["role"] for m in second] == ["user", "assistant", "user"]
    # the model's turn is sent back unchanged
    assert second[1]["content"][1]["id"] == "toolu_a"
    results = second[2]["content"]
    assert results[0] == {
        "type": "tool_result",
        "tool_use_id": "toolu_a",
        "content": "250 USD = 21625.00 INR",
        "is_error": False,
    }
    assert results[1]["tool_use_id"] == "toolu_b" and results[1]["is_error"] is True
    assert requests[0]["tools"][0]["name"] == "convert_currency"


def test_ask_with_tools_answers_directly_when_no_tool_is_needed() -> None:
    requests: list[dict] = []
    client = scripted_client(
        [message([{"type": "text", "text": "Hello!"}], "end_turn")], requests
    )
    assert ask_with_tools(client, "Hi") == "Hello!"
    assert len(requests) == 1
