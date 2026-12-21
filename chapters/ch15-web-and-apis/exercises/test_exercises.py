from datetime import date
from decimal import Decimal

import httpx
import pytest
from ex1_status import explain
from ex2_search_url import search_url
from ex3_repo_languages import fake_github, language_counts
from ex4_cursor_pages import fake_cursor_api, paginate_cursor
from ex5_fx_history import fake_rates, history, summary


@pytest.mark.parametrize(
    ("code", "text"),
    [
        (200, "200 OK: success"),
        (404, "404 Not Found: client error"),
        (429, "429 Too Many Requests: client error (worth retrying)"),
        (599, "599 Unknown: server error"),
    ],
)
def test_explain(code, text):
    assert explain(code) == text


def test_explain_range():
    with pytest.raises(ValueError):
        explain(42)


def test_search_url_escapes():
    url = search_url("https://s.example/search", "tea & coffee", 2, ["50% off"])
    assert url == "https://s.example/search?q=tea+%26+coffee&page=2&tag=50%25+off"


def test_languages():
    repos = (
        [{"language": "Python"}] * 150
        + [{"language": "Go"}] * 3
        + [{"language": None}]
        + [{"language": "PHP", "fork": True}]
    )
    with httpx.Client(
        base_url="https://api.github.com", transport=fake_github(repos)
    ) as c:
        assert language_counts(c, "u") == [("Python", 150), ("Go", 3), ("Unknown", 1)]


@pytest.mark.parametrize("total", [0, 49, 50, 120])
def test_cursor(total):
    with httpx.Client(
        base_url="https://x.example", transport=fake_cursor_api(total)
    ) as c:
        assert [i["n"] for i in paginate_cursor(c, "/e")] == list(range(total))


def test_history():
    with httpx.Client(
        base_url="https://api.frankfurter.dev/v2", transport=fake_rates()
    ) as c:
        series = history(c, "USD", "INR", date(2027, 1, 5), date(2027, 1, 31))
    assert series[0] == ("2027-01-05", Decimal("83.4"))
    assert summary(series) == "3 days, low 82.9, high 83.83, change +0.52%"
    assert summary([]) == "no data"
