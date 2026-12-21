import importlib.util
import json
import sys
from decimal import Decimal
from pathlib import Path
from types import ModuleType

import anthropic
import httpx2
import pytest

HERE = Path(__file__).parent
FAKE_KEY = "sk-ant-" + "a1B2" * 10


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"ch22_{name}", HERE / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def message(
    content: list[dict], stop_reason: str = "end_turn", tokens: int = 10
) -> dict:
    return {
        "id": "m",
        "type": "message",
        "role": "assistant",
        "model": "claude-opus-5-5",
        "content": content,
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": tokens, "output_tokens": tokens},
    }


def text(reply: str) -> dict:
    return message([{"type": "text", "text": reply}])


def scripted(replies: list[dict], requests: list[dict]) -> anthropic.Anthropic:
    def handler(request: httpx2.Request) -> httpx2.Response:
        requests.append(json.loads(request.content))
        return httpx2.Response(200, json=replies[len(requests) - 1])

    return anthropic.Anthropic(
        api_key=FAKE_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(
            transport=httpx2.MockTransport(handler)
        ),
    )


DAL = {
    "name": "Dal tadka",
    "servings": 4,
    "minutes": 40,
    "ingredients": [
        {"name": "toor dal", "quantity": "200", "unit": "g"},
        {"name": "onion", "quantity": "1", "unit": ""},
        {"name": "salt", "quantity": None, "unit": ""},
    ],
    "steps": ["Pressure-cook the dal.", "Make the tadka.", "Combine."],
}


def test_ex1_extract_and_scale() -> None:
    ex1 = load("ex1_recipe")
    requests: list[dict] = []
    recipe = ex1.extract_recipe(
        scripted([text(json.dumps(DAL))], requests), "Dal for four..."
    )
    assert "<recipe>" in requests[0]["messages"][0]["content"]
    bigger = ex1.scale(recipe, 6)
    assert bigger.servings == 6
    assert [i.quantity for i in bigger.ingredients] == [
        Decimal(300),
        Decimal("1.5"),
        None,
    ]
    assert str(bigger.ingredients[0].quantity) == "300"
    assert recipe.ingredients[0].quantity == Decimal(200)  # the original is unchanged


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("2 + 3 * 4", "14"),
        ("(1,499 + 299) * 1.18", "2121.64"),
        ("-2 ** 2", "-4"),
        ("10 / 4", "2.5"),
    ],
)
def test_ex2_calculator(expression: str, expected: str) -> None:
    ex2 = load("ex2_calculator_tool")
    assert ex2.evaluate(expression) == Decimal(expected)


@pytest.mark.parametrize(
    "expression",
    ["__import__('os').system('ls')", "1 / 0", "9 ** 9999", "x + 1", "True + 1", "2 +"],
)
def test_ex2_calculator_refuses_anything_else(expression: str) -> None:
    ex2 = load("ex2_calculator_tool")
    assert ex2.calculate.call({"expression": expression}).startswith("Error:")


def test_ex2_tool_schema() -> None:
    ex2 = load("ex2_calculator_tool")
    assert ex2.calculate.to_dict()["input_schema"]["required"] == ["expression"]


def test_ex3_repair_loop_sends_errors_back() -> None:
    ex3 = load("ex3_repair_loop")
    from pydantic import BaseModel

    class City(BaseModel):
        name: str
        population: int

    requests: list[dict] = []
    client = scripted(
        [
            text('{"name": "Jaipur", "population": "about 4 million"}'),
            text('{"name": "Jaipur", "population": 4000000}'),
        ],
        requests,
    )
    city = ex3.ask_for_model(client, "Describe Jaipur as JSON", City)
    assert city.population == 4_000_000
    assert len(requests) == 2
    assert (
        "population: Input should be a valid integer"
        in requests[1]["messages"][-1]["content"]
    )


def test_ex3_gives_up() -> None:
    ex3 = load("ex3_repair_loop")
    from pydantic import BaseModel

    class City(BaseModel):
        name: str

    with pytest.raises(ValueError, match="2 attempts"):
        ex3.ask_for_model(
            scripted([text("no"), text("still no")], []), "?", City, attempts=2
        )


def tool_turn(i: int, tokens: int) -> dict:
    return message(
        [{"type": "tool_use", "id": f"t{i}", "name": "lookup", "input": {}}],
        "tool_use",
        tokens,
    )


def test_ex4_finishes_within_budget() -> None:
    ex4 = load("ex4_token_budget")
    client = scripted(
        [tool_turn(1, 100), message([{"type": "text", "text": "Done"}], tokens=150)], []
    )
    answer, used = ex4.run_with_budget(
        client, "q", [], lambda name, args: "ok", token_budget=1000
    )
    assert (answer, used) == ("Done", 500)


def test_ex4_stops_when_over_budget() -> None:
    ex4 = load("ex4_token_budget")
    client = scripted([tool_turn(1, 300), tool_turn(2, 400)], [])
    with pytest.raises(ex4.BudgetExceeded, match="1,400 of 1,000"):
        ex4.run_with_budget(client, "q", [], lambda name, args: "ok", token_budget=1000)


def test_ex5_field_accuracy() -> None:
    ex5 = load("ex5_invoice_accuracy")
    expected = {
        "vendor": "CloudNest",
        "total": "3064.46",
        "due": None,
        "items": [1, 2, 3],
    }
    same = {"vendor": " cloudnest ", "total": 3064.460, "due": None, "items": [1, 2, 3]}
    wrong = {
        "vendor": "Cloud Nest Pvt Ltd",
        "total": "3,064.46",
        "due": "2026-12-15",
        "items": [1, 2],
    }
    assert all(ex5.compare(expected, same).values())
    scores = ex5.field_accuracy([(expected, same), (expected, wrong)])
    assert scores["total"] == 1.0
    assert scores["vendor"] == scores["due"] == scores["item_count"] == 0.5
