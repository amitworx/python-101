"""Chapter 10.3: NamedTuple and TypedDict.

Run it:
    uv run chapters/ch10-data-modelling/03-namedtuple-and-typeddict/main.py
"""

import json
from typing import NamedTuple, NotRequired, TypedDict


class Coordinate(NamedTuple):
    lat: float
    lon: float
    label: str = ""


class ChatMessage(TypedDict):
    """The shape of one message in an LLM chat API request."""

    role: str
    content: str
    name: NotRequired[str]


def to_degrees_text(c: Coordinate) -> str:
    lat, lon, label = c  # still unpacks like a tuple
    return f"{label or 'point'}: {abs(lat):.4f}°{'N' if lat >= 0 else 'S'}, {abs(lon):.4f}°{'E' if lon >= 0 else 'W'}"


def build_conversation(system: str, question: str) -> list[ChatMessage]:
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": question},
    ]


def main() -> None:
    jaipur = Coordinate(26.9124, 75.7873, "Jaipur")
    print(jaipur, jaipur.lat, jaipur[1])
    print(to_degrees_text(jaipur))
    print(to_degrees_text(Coordinate(-33.8688, 151.2093)))
    messages = build_conversation("You are a helpful tutor.", "What is a TypedDict?")
    print(json.dumps(messages, indent=2))
    print(type(messages[0]).__name__)  # at runtime it's just a dict


if __name__ == "__main__":
    main()
