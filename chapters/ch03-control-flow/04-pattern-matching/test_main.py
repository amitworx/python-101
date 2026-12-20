import pytest
from main import describe_point, handle_event, http_status_text, run_command


@pytest.mark.parametrize(
    ("code", "text"),
    [
        (200, "success"),
        (201, "success"),
        (302, "redirect"),
        (404, "not found"),
        (500, "server error"),
        (599, "server error"),
        (418, "other"),
    ],
)
def test_http_status_text(code, text):
    assert http_status_text(code) == text


@pytest.mark.parametrize(
    ("command", "reply"),
    [
        ("", "Say something!"),
        ("exit", "Goodbye."),
        ("go west", "You walk west."),
        ("go up", "You can only go north, south, east or west."),
        ("take lamp key", "You pick up: lamp, key."),
        ("take", "I don't understand 'take'."),
    ],
)
def test_run_command(command, reply):
    assert run_command(command) == reply


def test_describe_point():
    assert describe_point((0, 0)) == "the origin"
    assert describe_point((0, 5)) == "on the y-axis at 5"
    assert describe_point((2, 7)) == "at (2, 7)"


def test_handle_event():
    assert handle_event({"type": "message", "text": "Hi"}) == "New message: Hi"
    assert handle_event({"type": "payment", "amount": 10}) == "Payment received: 10.00"
    assert (
        handle_event({"type": "payment", "amount": -5})
        == "Ignoring event type 'payment'"
    )
    assert (
        handle_event({"type": "message", "text": 42}) == "Ignoring event type 'message'"
    )
    assert handle_event({"type": "error", "code": 401, "extra": 1}) == "Error 401"
    assert handle_event({}) == "Not an event"
