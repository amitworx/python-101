import httpx
import pytest
from main import fake_issue_tracker, paginate, send_with_retry


def client_for(handler):
    return httpx.Client(
        base_url="https://t.example", transport=httpx.MockTransport(handler)
    )


@pytest.mark.parametrize(
    ("total", "per_page", "pages"), [(23, 10, 3), (20, 10, 2), (0, 10, 1), (5, 50, 1)]
)
def test_paginate_gets_everything(total, per_page, pages):
    calls = []
    inner = fake_issue_tracker(total)

    def handler(request):
        calls.append(request.url)
        return inner(request)

    with client_for(handler) as c:
        items = list(paginate(c, "/issues", per_page=per_page))
    assert [i["id"] for i in items] == list(range(1, total + 1))
    assert len(calls) == pages


def test_paginate_is_lazy():
    with client_for(fake_issue_tracker(100)) as c:
        first = next(paginate(c, "/issues"))
    assert first["id"] == 1


def test_retry_after_is_respected():
    waits = []
    with client_for(fake_issue_tracker(3, fail_first=2)) as c:
        items = list(paginate(c, "/issues", sleep=waits.append))
    assert len(items) == 3 and waits == [1.0, 1.0]


def test_gives_up_and_returns_last_response():
    waits = []
    with client_for(lambda r: httpx.Response(503)) as c:
        response = send_with_retry(
            c, c.build_request("GET", "/x"), attempts=3, sleep=waits.append
        )
    assert response.status_code == 503 and waits == [1, 2]


def test_connection_errors_retry_then_raise():
    def handler(request):
        raise httpx.ConnectError("down", request=request)

    waits = []
    with client_for(handler) as c, pytest.raises(httpx.ConnectError):
        send_with_retry(c, c.build_request("GET", "/x"), attempts=3, sleep=waits.append)
    assert waits == [1, 2]
