import io
import json
from datetime import datetime
from unittest.mock import Mock, patch

import main
import pytest
from main import Notifier, current_temperature, greeting

SAMPLE = {"current": {"temperature_2m": 31.5}}


def test_with_a_fake_function():
    """Option 1: dependency injection — pass a fake instead of the real thing."""
    urls = []

    def fake_fetch(url):
        urls.append(url)
        return SAMPLE

    assert current_temperature(26.9, 75.8, fetch=fake_fetch) == 31.5
    assert "latitude=26.9" in urls[0]


def test_with_a_mock():
    """Option 2: a Mock records how it was called."""
    fetch = Mock(return_value=SAMPLE)
    assert current_temperature(1, 2, fetch=fetch) == 31.5
    fetch.assert_called_once()
    assert "longitude=2" in fetch.call_args.args[0]


def test_patch_urlopen():
    """Option 3: patch — replace a name inside a module for the length of the test."""
    body = io.BytesIO(json.dumps(SAMPLE).encode())
    with patch.object(main.urllib.request, "urlopen") as fake_urlopen:
        fake_urlopen.return_value.__enter__.return_value = body
        assert current_temperature(1, 2) == 31.5
    assert fake_urlopen.call_args.kwargs["timeout"] == 10


def test_monkeypatch(monkeypatch):
    """Option 4: pytest's monkeypatch fixture undoes the change after the test."""
    monkeypatch.setattr(main, "fetch_json", lambda url: SAMPLE)
    assert main.current_temperature(0, 0, fetch=main.fetch_json) == 31.5


def test_network_errors_propagate():
    fetch = Mock(side_effect=TimeoutError("too slow"))
    with pytest.raises(TimeoutError):
        current_temperature(0, 0, fetch=fetch)


@pytest.mark.parametrize(
    ("hour", "expected"),
    [(9, "Good morning"), (12, "Good afternoon"), (20, "Good evening")],
)
def test_greeting_with_a_fixed_clock(hour, expected):
    assert greeting(now=lambda: datetime(2027, 1, 1, hour)) == expected


def test_notifier_sends_only_when_hot():
    send = Mock()
    notifier = Notifier(send)
    assert notifier.heat_alert("Jaipur", 38, "asha@example.com") is False
    send.assert_not_called()
    assert notifier.heat_alert("Jaipur", 44.6, "asha@example.com") is True
    send.assert_called_once_with(
        "asha@example.com", "Heat alert for Jaipur: 45°C. Stay indoors 12–4 pm."
    )
