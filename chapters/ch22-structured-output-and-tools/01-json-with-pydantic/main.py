"""Chapter 22.1: getting JSON you can trust out of a language model.

Run it (works without an API key; set ANTHROPIC_API_KEY to call Claude):
    uv run chapters/ch22-structured-output-and-tools/01-json-with-pydantic/main.py
"""

import json
import os
import re
from datetime import date
from decimal import Decimal
from typing import Literal

import anthropic
from pydantic import BaseModel, Field, ValidationError

MODEL = "claude-opus-5-5"


class Event(BaseModel):
    """One event, pulled out of a message or a web page."""

    title: str
    day: date = Field(description="The date of the event, as YYYY-MM-DD")
    city: str
    kind: Literal["workshop", "talk", "meetup", "concert", "other"]
    price_inr: Decimal | None = Field(
        default=None,
        ge=0,
        description="Ticket price in rupees; null if free or not stated",
    )
    tags: list[str] = Field(
        default_factory=list, description="Up to five short topic tags"
    )


class ExtractionError(Exception):
    """The model's answer couldn't be turned into an Event."""

    def __init__(self, message: str, problems: list[str] | None = None) -> None:
        super().__init__(message)
        self.problems = problems or []


# --- 1. The fragile way: ask for JSON and hope -----------------------------------


def strip_code_fence(text: str) -> str:
    """Models often wrap JSON in ```json fences, or add a sentence before it."""
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    return match.group(0) if match else text


def parse_event(text: str) -> Event:
    """Validate whatever the model wrote; every way it can go wrong becomes one error type."""
    try:
        return Event.model_validate_json(strip_code_fence(text))
    except ValidationError as exc:
        problems = [
            f"{'.'.join(map(str, e['loc'])) or 'reply'}: {e['msg']}"
            for e in exc.errors()
        ]
        raise ExtractionError(
            f"{len(problems)} problem(s) in the reply", problems
        ) from exc


def extract_by_asking(client: anthropic.Anthropic, message: str) -> Event:
    schema = json.dumps(Event.model_json_schema(), indent=2)
    prompt = (
        "Extract the event from the message below. Reply with only a JSON object "
        f"matching this JSON Schema:\n{schema}\n\n<message>\n{message}\n</message>"
    )
    response = client.messages.create(
        model=MODEL, max_tokens=2048, messages=[{"role": "user", "content": prompt}]
    )
    text = "".join(b.text for b in response.content if b.type == "text")
    return parse_event(text)


# --- 2. The reliable way: structured outputs ---------------------------------------


def extract_event(client: anthropic.Anthropic, message: str) -> Event:
    """The API constrains the answer to Event's schema; the SDK validates it into an Event."""
    try:
        response = client.messages.parse(
            model=MODEL,
            max_tokens=2048,
            system="You extract event details from messages. Use null for anything not stated.",
            messages=[{"role": "user", "content": f"<message>\n{message}\n</message>"}],
            output_format=Event,
        )
    except ValidationError as exc:
        # parse() validates as it reads: an answer that was cut off, or a value that breaks a
        # rule the API can't enforce (like ge=0), fails here
        raise ExtractionError("The answer didn't match the schema.") from exc
    if response.stop_reason == "refusal":
        raise ExtractionError("The model declined this request.")
    if response.stop_reason == "max_tokens":
        raise ExtractionError("The answer was cut off: raise max_tokens.")
    if response.parsed_output is None:
        raise ExtractionError("No structured output in the response.")
    return response.parsed_output


SAMPLE = (
    "Hi all! Jaipur Python meetup is back: 'Async without tears' on Sat 16 Jan 2027 at "
    "the Malviya Nagar library. Entry ₹199, includes chai. Bring a laptop!"
)

REPLIES = {
    "clean": '{"title": "Async without tears", "day": "2027-01-16", "city": "Jaipur", '
    '"kind": "meetup", "price_inr": 199, "tags": ["python", "async"]}',
    "fenced": 'Sure! Here is the JSON:\n```json\n{"title": "Async without tears", '
    '"day": "2027-01-16", "city": "Jaipur", "kind": "meetup", "price_inr": "199"}\n```',
    "no JSON": "I couldn't find an event in this message, sorry!",
    "wrong date": '{"title": "Async without tears", "day": "16/01/2027", '
    '"city": "Jaipur", "kind": "meetup"}',
    "made-up kind": '{"title": "Async without tears", "day": "2027-01-16", '
    '"city": "Jaipur", "kind": "hackathon", "price_inr": -5}',
}


def main() -> None:
    print("Schema fields:", ", ".join(Event.model_json_schema()["properties"]))
    print()
    print("What Pydantic makes of five replies a model might give:")
    for label, reply in REPLIES.items():
        try:
            event = parse_event(reply)
            print(
                f"  {label:<13} OK   {event.title!r} on {event.day:%d %b %Y}, ₹{event.price_inr}"
            )
        except ExtractionError as exc:
            print(f"  {label:<13} FAIL {'; '.join(exc.problems)}")

    if os.environ.get("ANTHROPIC_API_KEY"):
        print()
        print(extract_event(anthropic.Anthropic(), SAMPLE).model_dump_json(indent=2))


if __name__ == "__main__":
    main()
