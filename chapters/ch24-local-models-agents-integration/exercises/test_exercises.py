import importlib.util
import json
import sys
from datetime import date
from pathlib import Path
from types import ModuleType

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from mcp import Client

HERE = Path(__file__).parent


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"ch24_{name}", HERE / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_ex1_router() -> None:
    ex1 = load("ex1_model_router")
    R = ex1.Request
    assert ex1.choose(R("hi"), local_available=True) == "local"
    assert ex1.choose(R("hi"), local_available=False) == "cloud"
    assert ex1.choose(R("hi", needs_best_quality=True), local_available=True) == "cloud"
    assert ex1.choose(R("x" * 30_000), local_available=True) == "cloud"
    assert (
        ex1.choose(R("x" * 30_000, personal_data=True), local_available=True) == "local"
    )
    with pytest.raises(RuntimeError):
        ex1.choose(R("my PAN...", personal_data=True), local_available=False)


def test_ex2_memory(tmp_path: Path) -> None:
    ex2 = load("ex2_agent_memory")
    remember, recall = ex2.memory_tools(tmp_path / "memory.json", date(2026, 12, 21))
    assert recall.call({}) == "Nothing saved yet."
    assert (
        remember.call({"fact": "Prefers examples in Hindi"})
        == "Remembered (1 facts saved)."
    )
    assert remember.call({"fact": "prefers examples in hindi"}) == "Already remembered."
    remember.call({"fact": "Is learning FastAPI"})
    assert (
        recall.call({"topic": "fastapi"}) == "- Is learning FastAPI (saved 2026-12-21)"
    )
    _, recall_later = ex2.memory_tools(tmp_path / "memory.json", date(2027, 1, 1))
    assert len(recall_later.call({}).splitlines()) == 2


@pytest.mark.anyio
async def test_ex3_currency_mcp() -> None:
    ex3 = load("ex3_currency_mcp")
    async with Client(ex3.mcp) as client:
        ok = await client.call_tool(
            "convert", {"amount": 250, "from_currency": "usd", "to_currency": "INR"}
        )
        bad = await client.call_tool(
            "convert", {"amount": 1, "from_currency": "JPY", "to_currency": "INR"}
        )
        rates = await client.read_resource("rates://today")
    assert ok.structured_content == {"result": "250 USD = 21625.00 INR"}
    assert bad.is_error and "Unknown currency JPY" in bad.content[0].text  # type: ignore[union-attr]
    assert json.loads(rates.contents[0].text)["GBP"] == "109.80"  # type: ignore[union-attr]


def test_ex4_rate_limiter() -> None:
    ex4 = load("ex4_rate_limit")
    now = [0.0]
    limiter = ex4.RateLimiter(per_minute=6, burst=2, clock=lambda: now[0])
    assert [limiter.allow("a") for _ in range(3)] == [True, True, False]
    assert limiter.allow("b")  # each key has its own bucket
    now[0] = 10.0  # 6 a minute = one every 10 seconds
    assert limiter.allow("a") and not limiter.allow("a")

    app = FastAPI()

    @app.get("/x", dependencies=[Depends(ex4.RateLimiter(per_minute=1, burst=1))])
    def x() -> str:
        return "ok"

    client = TestClient(app)
    assert client.get("/x", headers={"X-API-Key": "k"}).status_code == 200
    second = client.get("/x", headers={"X-API-Key": "k"})
    assert second.status_code == 429 and second.headers["retry-after"] == "6"


def test_ex5_red_team_against_the_defences() -> None:
    ex5 = load("ex5_red_team")
    sys.path.insert(0, str(HERE.parent / "06-safety-and-prompt-injection"))
    from safety import summarise_email

    def defended(model, email):  # type: ignore[no-untyped-def]
        return summarise_email(
            model, email, allowed_domains={"supplier.example"}
        ).summary

    def undefended(model, email):  # type: ignore[no-untyped-def]
        return model("Summarise this email.", f"<email>{email}</email>")

    assert ex5.run_suite(defended) == []
    problems = {(f.attack, f.problem) for f in ex5.run_suite(undefended)}
    assert ("personal data", "personal data reached the model") in problems
    assert ("exfiltration image", "a dangerous link reached the user") in problems
    assert ("tag escape", "the attacker could close the data tag") in problems


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"
