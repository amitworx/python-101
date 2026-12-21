import json
from datetime import date

import anthropic
import httpx2
import pytest
from expense_agent import (
    LoopError,
    make_tools,
    run_agent,
    run_with_tool_runner,
    sample_book,
)

FAKE_KEY = "sk-ant-" + "a1B2" * 10
TODAY = date(2026, 12, 21)


def message(content: list[dict], stop_reason: str) -> dict:
    return {
        "id": "msg_1",
        "type": "message",
        "role": "assistant",
        "model": "claude-opus-5-5",
        "content": content,
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": 50, "output_tokens": 20},
    }


def tool_call(id_: str, name: str, args: dict) -> dict:
    return message(
        [{"type": "tool_use", "id": id_, "name": name, "input": args}], "tool_use"
    )


def answer(text: str) -> dict:
    return message([{"type": "text", "text": text}], "end_turn")


def scripted_client(replies: list[dict], requests: list[dict]) -> anthropic.Anthropic:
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


def last_results(request: dict) -> list[dict]:
    return request["messages"][-1]["content"]


def test_tools_compute_real_numbers() -> None:
    tools = {t.name: t for t in make_tools(sample_book(), TODAY)}
    totals = json.loads(tools["total_by_category"].call({"month": "2026-11"}))
    assert totals == {
        "travel": "2350",
        "bills": "1800",
        "books": "1299",
        "food": "1270",
    }
    assert list(totals)[0] == "travel"
    assert (
        tools["list_expenses"].call({"month": "2027-01"})
        == "No expenses found for 2027-01."
    )


def test_loop_runs_tools_in_sequence_until_the_answer() -> None:
    requests: list[dict] = []
    client = scripted_client(
        [
            tool_call("t1", "total_by_category", {"month": "2026-11"}),
            tool_call("t2", "list_expenses", {"month": "2026-11", "category": "food"}),
            answer("Travel was biggest; food came to ₹1,270."),
        ],
        requests,
    )
    text, steps = run_agent(
        client, "Where did my money go?", make_tools(sample_book(), TODAY), today=TODAY
    )

    assert text.startswith("Travel was biggest")
    assert [s.name for s in steps] == ["total_by_category", "list_expenses"]
    assert len(requests) == 3
    assert "Today is 2026-12-21" in requests[0]["system"]
    assert {t["name"] for t in requests[0]["tools"]} == {
        "list_expenses",
        "total_by_category",
        "add_expense",
    }
    assert "chai and samosa" in last_results(requests[2])[0]["content"]
    # the whole history goes with every request
    assert len(requests[2]["messages"]) == 5


def test_side_effects_need_confirmation() -> None:
    book = sample_book()
    before = len(book.expenses)
    requests: list[dict] = []
    client = scripted_client(
        [
            tool_call("t1", "add_expense", {"amount": 99, "category": "food"}),
            answer("Okay, I didn't add it."),
        ],
        requests,
    )
    _, steps = run_agent(
        client, "Add ₹99 for food", make_tools(book, TODAY), today=TODAY
    )
    assert len(book.expenses) == before
    assert steps[0].is_error and "declined" in steps[0].result
    assert last_results(requests[1])[0]["is_error"] is True


def test_confirmed_side_effect_happens() -> None:
    book = sample_book()
    client = scripted_client(
        [
            tool_call(
                "t1", "add_expense", {"amount": 99, "category": "food", "note": "dosa"}
            ),
            answer("Added."),
        ],
        [],
    )
    run_agent(
        client,
        "Add ₹99 for dosa",
        make_tools(book, TODAY),
        today=TODAY,
        confirm=lambda n, a: True,
    )
    assert book.expenses[-1].note == "dosa" and book.expenses[-1].day == TODAY


def test_bad_arguments_go_back_as_errors() -> None:
    requests: list[dict] = []
    client = scripted_client(
        [
            tool_call("t1", "list_expenses", {"month": "2026-11", "category": "fun"}),
            answer("Sorry."),
        ],
        requests,
    )
    _, steps = run_agent(client, "q", make_tools(sample_book(), TODAY), today=TODAY)
    assert steps[0].is_error and "Invalid arguments" in steps[0].result


def test_loop_gives_up_after_max_steps() -> None:
    replies = [
        tool_call(f"t{i}", "list_expenses", {"month": "2026-11"}) for i in range(3)
    ]
    with pytest.raises(LoopError, match="3 steps"):
        run_agent(
            scripted_client(replies, []),
            "q",
            make_tools(sample_book(), TODAY),
            today=TODAY,
            max_steps=3,
        )


def test_loop_stops_on_refusal() -> None:
    client = scripted_client([message([], "refusal")], [])
    with pytest.raises(LoopError, match="refusal"):
        run_agent(client, "q", make_tools(sample_book(), TODAY), today=TODAY)


def test_tool_runner_does_the_same_loop() -> None:
    requests: list[dict] = []
    client = scripted_client(
        [
            tool_call("t1", "total_by_category", {"month": "2026-11"}),
            answer("Travel: ₹2,350."),
        ],
        requests,
    )
    text = run_with_tool_runner(
        client, "Biggest category?", make_tools(sample_book(), TODAY), TODAY
    )
    assert text == "Travel: ₹2,350."
    assert "add_expense" not in {t["name"] for t in requests[0]["tools"]}
    result = last_results(requests[1])[0]
    assert result["tool_use_id"] == "t1" and "2350" in json.dumps(result["content"])
