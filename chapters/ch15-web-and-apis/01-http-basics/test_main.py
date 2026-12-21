import pytest
from main import BOOKS, request, running_server


@pytest.fixture
def base():
    saved = dict(BOOKS)
    with running_server() as url:
        yield url
    BOOKS.clear()
    BOOKS.update(saved)


def test_get_list(base):
    status, headers, body = request("GET", f"{base}/books")
    assert status == 200 and headers["Content-Type"] == "application/json"
    assert body["books"][0]["title"] == "Python 101"


def test_post_then_get(base):
    status, _, created = request("POST", f"{base}/books", {"title": "New"})
    assert status == 201 and created["id"] == 2
    assert request("GET", f"{base}/books/2")[2]["title"] == "New"


@pytest.mark.parametrize(
    ("method", "path", "body", "code"),
    [
        ("GET", "/books/99", None, 404),
        ("GET", "/nope", None, 404),
        ("POST", "/books", {"x": 1}, 400),
    ],
)
def test_errors(base, method, path, body, code):
    assert request(method, base + path, body)[0] == code
