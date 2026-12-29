import json
from collections.abc import AsyncIterator

import anthropic
import httpx2
import pytest
from ai_api import ClaudeModel, Completion, app, get_model
from fastapi.testclient import TestClient

FAKE_KEY = "sk-ant-" + "a1B2" * 10
CALLER_KEY = "caller-" + "x9" * 8


class FakeModel:
    def __init__(self, fail: Exception | None = None) -> None:
        self.calls: list[tuple[str, str, int]] = []
        self.fail = fail

    async def complete(self, system: str, prompt: str, max_tokens: int) -> Completion:
        self.calls.append((system, prompt, max_tokens))
        if self.fail:
            raise self.fail
        return Completion("Short summary.", 120, 8)

    async def stream(
        self, system: str, prompt: str, max_tokens: int
    ) -> AsyncIterator[str]:
        self.calls.append((system, prompt, max_tokens))
        for piece in ["A list ", "holds ", "items."]:
            yield piece
        if self.fail:
            raise self.fail


def status_error(
    cls: type[anthropic.APIStatusError], code: int
) -> anthropic.APIStatusError:
    request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    return cls("boom", response=httpx2.Response(code, request=request), body=None)


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch):  # type: ignore[no-untyped-def]
    monkeypatch.setenv("AI_API_KEY", CALLER_KEY)
    monkeypatch.setenv("ANTHROPIC_API_KEY", FAKE_KEY)
    with TestClient(app) as c:  # runs the lifespan
        yield c
    app.dependency_overrides.clear()


def use(model: FakeModel) -> FakeModel:
    app.dependency_overrides[get_model] = lambda: model
    return model


TEXT = "Python lists are ordered, changeable collections. " * 3
HEADERS = {"X-API-Key": CALLER_KEY}


def test_health_needs_no_key(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_summarise(client: TestClient) -> None:
    model = use(FakeModel())
    response = client.post(
        "/summarise", json={"text": TEXT, "words": 30}, headers=HEADERS
    )
    assert response.status_code == 200
    assert response.json() == {
        "summary": "Short summary.",
        "input_tokens": 120,
        "output_tokens": 8,
    }
    system, prompt, max_tokens = model.calls[0]
    assert "at most 30 words" in prompt and "<text>" in prompt and max_tokens == 2138


@pytest.mark.parametrize(
    ("body", "headers", "status"),
    [
        ({"text": TEXT}, {}, 401),
        ({"text": TEXT}, {"X-API-Key": "wrong"}, 401),
        ({"text": "too short"}, HEADERS, 422),
        ({"text": "x" * 20_001}, HEADERS, 422),
        ({"text": TEXT, "words": 1000}, HEADERS, 422),
    ],
)
def test_summarise_rejects_bad_requests_before_calling_the_model(
    client: TestClient, body, headers, status
) -> None:  # type: ignore[no-untyped-def]
    model = use(FakeModel())
    assert client.post("/summarise", json=body, headers=headers).status_code == status
    assert model.calls == []


@pytest.mark.parametrize(
    ("error", "status"),
    [
        (status_error(anthropic.RateLimitError, 429), 503),
        (status_error(anthropic.InternalServerError, 500), 502),
    ],
)
def test_model_errors_become_clear_http_errors(
    client: TestClient, error: Exception, status: int
) -> None:
    use(FakeModel(fail=error))
    response = client.post("/summarise", json={"text": TEXT}, headers=HEADERS)
    assert response.status_code == status
    assert "boom" not in response.text  # internal details stay in the log


def events(text: str) -> list[tuple[str, dict]]:
    found = []
    for block in text.strip().split("\n\n"):
        event, data = block.split("\n")
        found.append(
            (event.removeprefix("event: "), json.loads(data.removeprefix("data: ")))
        )
    return found


def test_chat_streams_server_sent_events(client: TestClient) -> None:
    use(FakeModel())
    with client.stream(
        "POST", "/chat", json={"message": "What is a list?"}, headers=HEADERS
    ) as response:
        assert response.headers["content-type"].startswith("text/event-stream")
        body = response.read().decode()
    found = events(body)
    assert "".join(d["text"] for e, d in found if e == "text") == "A list holds items."
    assert found[-1] == ("done", {})


def test_chat_reports_errors_mid_stream(client: TestClient) -> None:
    use(FakeModel(fail=status_error(anthropic.InternalServerError, 500)))
    response = client.post("/chat", json={"message": "Hi"}, headers=HEADERS)
    assert response.status_code == 200  # already sent before the failure
    assert events(response.text)[-1][0] == "error"


@pytest.mark.anyio
async def test_claude_model_complete() -> None:
    def handler(request: httpx2.Request) -> httpx2.Response:
        body = json.loads(request.content)
        assert body["system"] == "S" and body["max_tokens"] == 50
        return httpx2.Response(
            200,
            json={
                "id": "m",
                "type": "message",
                "role": "assistant",
                "model": "claude-opus-5-6",
                "content": [{"type": "text", "text": " Done. "}],
                "stop_reason": "end_turn",
                "stop_sequence": None,
                "usage": {"input_tokens": 7, "output_tokens": 2},
            },
        )

    claude = anthropic.AsyncAnthropic(
        api_key=FAKE_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultAsyncHttpxClient(
            transport=httpx2.MockTransport(handler)
        ),
    )
    assert await ClaudeModel(claude).complete("S", "P", 50) == Completion("Done.", 7, 2)


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"
