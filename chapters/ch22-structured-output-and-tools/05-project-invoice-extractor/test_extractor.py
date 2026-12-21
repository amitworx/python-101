import csv
import json
from decimal import Decimal
from pathlib import Path

import anthropic
import httpx2
import pytest
from extractor import (
    HERE,
    ClaudeExtractor,
    RecordedExtractor,
    Result,
    main,
    process,
    write_csv,
)
from invoice_models import Invoice
from pydantic import ValidationError

FAKE_KEY = "sk-ant-" + "a1B2" * 10
RECORDED = HERE / "data" / "recorded"


def recorded(name: str) -> dict:
    return json.loads((RECORDED / f"{name}.json").read_text(encoding="utf-8"))


def test_clean_invoices_have_no_problems() -> None:
    for name in ("inv-sharma-stationers", "inv-cloudnest"):
        assert Invoice.model_validate(recorded(name)).problems() == []


def test_the_caterers_total_is_wrong_on_paper() -> None:
    invoice = Invoice.model_validate(recorded("inv-chai-point"))
    assert invoice.problems() == ["subtotal + tax = 5040.00, but total says 5240.00"]


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        (
            lambda d: d["items"][0].update(amount="2500.00"),
            "line 1: 40 x 65.00 = 2600.00, not 2500.00",
        ),
        (
            lambda d: d.update(tax="1200.00"),
            "18% of 6780.00 is 1220.40, but tax says 1200.00",
        ),
        (
            lambda d: d.update(due="2026-12-01"),
            "due date 2026-12-01 is before the invoice date 2026-12-14",
        ),
    ],
)
def test_problems_catch_each_rule(change, expected: str) -> None:  # type: ignore[no-untyped-def]
    data = recorded("inv-sharma-stationers")
    change(data)
    assert expected in Invoice.model_validate(data).problems()


def test_one_paisa_of_rounding_is_allowed() -> None:
    data = recorded("inv-sharma-stationers") | {"tax": "1220.41", "total": "8000.41"}
    assert Invoice.model_validate(data).problems() == []


def test_gstin_must_have_the_right_shape() -> None:
    with pytest.raises(ValidationError):
        Invoice.model_validate(
            recorded("inv-cloudnest") | {"vendor_gstin": "27-AAFCC-5678"}
        )


def test_process_reports_ok_check_and_error(tmp_path: Path) -> None:
    for name in ("inv-cloudnest", "inv-chai-point", "inv-missing"):
        (tmp_path / f"{name}.txt").write_text("...", encoding="utf-8")
    results = process(tmp_path, RecordedExtractor())  # no recording for inv-missing
    assert [r.status for r in results] == ["check", "ok", "error"]
    assert results[2].error.startswith("FileNotFoundError")


def test_write_csv(tmp_path: Path) -> None:
    results = process(HERE / "data" / "invoices", RecordedExtractor())
    results.append(Result("broken.txt", error="ValueError: no structured output"))
    out = tmp_path / "out.csv"
    write_csv(results, out)
    rows = list(csv.DictReader(out.open(encoding="utf-8")))
    assert [r["status"] for r in rows] == ["check", "ok", "ok", "error"]
    assert rows[1]["total"] == "3064.46" and rows[1]["items"] == "3"
    assert (
        rows[3]["notes"] == "ValueError: no structured output"
        and rows[3]["vendor"] == ""
    )


def test_claude_extractor_sends_the_invoice_and_schema() -> None:
    seen: dict = {}

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.update(json.loads(request.content))
        body = {
            "id": "msg_1",
            "type": "message",
            "role": "assistant",
            "model": "claude-opus-5-5",
            "content": [
                {"type": "text", "text": json.dumps(recorded("inv-cloudnest"))}
            ],
            "stop_reason": "end_turn",
            "stop_sequence": None,
            "usage": {"input_tokens": 400, "output_tokens": 300},
        }
        return httpx2.Response(200, json=body)

    client = anthropic.Anthropic(
        api_key=FAKE_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(
            transport=httpx2.MockTransport(handler)
        ),
    )
    text = (HERE / "data" / "invoices" / "inv-cloudnest.txt").read_text(
        encoding="utf-8"
    )
    invoice = ClaudeExtractor(client)("inv-cloudnest", text)
    assert invoice.total == Decimal("3064.46")
    assert "CN-88213" in seen["messages"][0]["content"]
    assert "never correct a number" in seen["system"]
    assert "items" in seen["output_config"]["format"]["schema"]["properties"]


def test_main_offline(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    main(["--offline", "--out", str(tmp_path / "x.csv")])
    out = capsys.readouterr().out
    assert "recorded answers" in out and "check inv-chai-point.txt" in out
    assert (tmp_path / "x.csv").exists()
