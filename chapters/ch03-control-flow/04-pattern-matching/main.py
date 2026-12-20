"""Chapter 3.4: structural pattern matching with match and case.

Run it:
    uv run chapters/ch03-control-flow/04-pattern-matching/main.py
"""


def http_status_text(code: int) -> str:
    """Match against literal values; | means 'or'; _ matches anything."""
    match code:
        case 200 | 201:
            return "success"
        case 301 | 302:
            return "redirect"
        case 404:
            return "not found"
        case 429:
            return "too many requests, slow down"
        case code if 500 <= code <= 599:
            return "server error"
        case _:
            return "other"


def run_command(text: str) -> str:
    """Match the SHAPE of a list of words and capture parts of it."""
    match text.split():
        case []:
            return "Say something!"
        case ["quit" | "exit"]:
            return "Goodbye."
        case ["go", direction] if direction in {"north", "south", "east", "west"}:
            return f"You walk {direction}."
        case ["go", _]:
            return "You can only go north, south, east or west."
        case ["take", *items] if items:
            return f"You pick up: {', '.join(items)}."
        case _:
            return f"I don't understand {text!r}."


def describe_point(point: tuple[float, float]) -> str:
    match point:
        case (0, 0):
            return "the origin"
        case (0, y):
            return f"on the y-axis at {y}"
        case (x, 0):
            return f"on the x-axis at {x}"
        case (x, y):
            return f"at ({x}, {y})"


def handle_event(event: dict) -> str:
    """Match dictionaries by keys, the way JSON from an API arrives."""
    match event:
        case {"type": "message", "text": str(text)}:
            return f"New message: {text}"
        case {"type": "payment", "amount": int(amount) | float(amount)} if amount > 0:
            return f"Payment received: {amount:,.2f}"
        case {"type": "error", "code": code}:
            return f"Error {code}"
        case {"type": other}:
            return f"Ignoring event type {other!r}"
        case _:
            return "Not an event"


def main() -> None:
    for code in (200, 404, 429, 503, 418):
        print(code, "->", http_status_text(code))
    for cmd in ("go north", "go up", "take lamp key", "quit", "dance"):
        print(f"> {cmd:<14} {run_command(cmd)}")
    for p in ((0, 0), (0, 5), (3, 0), (2, 7)):
        print(p, "is", describe_point(p))
    events = [
        {"type": "message", "text": "Hello!"},
        {"type": "payment", "amount": 1499.5},
        {"type": "error", "code": 401},
        {"type": "typing"},
        {"text": "no type"},
    ]
    for event in events:
        print(handle_event(event))


if __name__ == "__main__":
    main()
