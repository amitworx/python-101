import json
from datetime import date
from decimal import Decimal

import anthropic
import httpx2
import pytest
from main import Event, ExtractionError, extract_by_asking, extract_event, parse_event

FAKE_KEY = "sk-ant-" + "a1B2" * 10
GOOD = {
    "title": "Async without tears",
    "day": "2027-01-16",
    "city": "Jaipur",
    "kind": "meetup",
    "price_inr": 199,
    "tags": ["python"],
}


def message(text: str, stop_reason: str = "end_turn", blocks: bool = True) -> dict:
    return {
        "id": "msg_1",
        "type": "message",
        "role": "assistant",
        "model": "claude-opus-5-5",
        "content": [{"type": "text", "text": text}] if blocks else [],
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": 100, "output_tokens": 40},
    }


def client_replying(
    text: str, seen: dict, stop_reason: str = "end_turn", blocks: bool = True
) -> anthropic.Anthropic:
    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.update(json.loads(request.content))
        return httpx2.Response(200, json=message(text, stop_reason, blocks))

    return anthropic.Anthropic(
        api_key=FAKE_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(
            transport=httpx2.MockTransport(handler)
        ),
    )


def test_parse_event_accepts_fenced_json_and_converts_types() -> None:
    event = parse_event("Here you go:\n```json\n" + json.dumps(GOOD) + "\n```")
    assert event.day == date(2027, 1, 16)
    assert event.price_inr == Decimal(199)


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"day": "16/01/2027"}, "day"),
        ({"kind": "party"}, "kind"),
        ({"price_inr": -1}, "price_inr"),
    ],
)
def test_parse_event_reports_the_bad_field(change: dict, field: str) -> None:
    with pytest.raises(ExtractionError) as info:
        parse_event(json.dumps(GOOD | change))
    assert info.value.problems[0].startswith(field)


def test_parse_event_rejects_prose() -> None:
    with pytest.raises(ExtractionError):
        parse_event("No event here.")


def test_extract_by_asking_puts_the_schema_in_the_prompt() -> None:
    seen: dict = {}
    event = extract_by_asking(client_replying(json.dumps(GOOD), seen), "msg")
    assert '"price_inr"' in seen["messages"][0]["content"]
    assert event.city == "Jaipur"


def test_extract_event_sends_a_json_schema_and_returns_an_event() -> None:
    seen: dict = {}
    event = extract_event(client_replying(json.dumps(GOOD), seen), "msg")
    fmt = seen["output_config"]["format"]
    assert fmt["type"] == "json_schema"
    assert fmt["schema"]["additionalProperties"] is False
    assert set(fmt["schema"]["required"]) >= {"title", "day", "city", "kind"}
    assert event == Event.model_validate(GOOD)


def test_extract_event_handles_refusal_truncation_and_broken_rules() -> None:
    with pytest.raises(ExtractionError, match="declined"):
        extract_event(client_replying("", {}, "refusal", blocks=False), "msg")
    with pytest.raises(ExtractionError, match="match the schema"):
        extract_event(client_replying('{"title": "Async', {}, "max_tokens"), "msg")
    # the API can't enforce ge=0, so the SDK checks it on our side
    with pytest.raises(ExtractionError, match="match the schema"):
        extract_event(client_replying(json.dumps(GOOD | {"price_inr": -5}), {}), "msg")
