"""Four layers of tests for LLM code, from cheapest to most realistic. None of them needs a key."""

from pathlib import Path

import pytest
from fake_claude import FakeClaude, HTTPError, json_reply, refusal, text
from reviews import ReviewError, build_prompt, summarise

GOOD = {
    "sentiment": "mixed",
    "stars": 3,
    "summary": "Great sound, weak strap.",
    "issues": ["strap broke"],
}
SNAPSHOTS = Path(__file__).parent / "snapshots"


# 1. Pure functions: no model involved at all
def test_build_prompt_wraps_and_trims() -> None:
    prompt = build_prompt("  Loud and clear.  ", "Speaker")
    assert prompt == "<product>Speaker</product>\n<review>\nLoud and clear.\n</review>"


def test_build_prompt_rejects_empty_reviews() -> None:
    with pytest.raises(ReviewError):
        build_prompt("   ", "Speaker")


# 2. Snapshot: a prompt change shows up as a test failure you must accept on purpose
def test_system_prompt_matches_snapshot() -> None:
    from reviews import SYSTEM

    snapshot = SNAPSHOTS / "system_prompt.txt"
    if not snapshot.exists():  # first run: record it
        snapshot.write_text(SYSTEM, encoding="utf-8")
    assert snapshot.read_text(encoding="utf-8") == SYSTEM, (
        "System prompt changed: review, then delete the snapshot"
    )


# 3. Request and response contract: real SDK, scripted replies
def test_summarise_sends_the_right_request_and_parses_the_reply() -> None:
    fake = FakeClaude([json_reply(GOOD)])
    summary = summarise(fake.client(), "Great sound, but the strap broke.", "Speaker")

    assert summary.sentiment == "mixed" and summary.issues == ["strap broke"]
    request = fake.last
    assert request["model"] == "claude-opus-5-5"
    assert "faithful" in request["system"]
    assert "<review>" in request["messages"][0]["content"]
    assert request["output_config"]["format"]["type"] == "json_schema"


# 4. The unhappy paths, which real APIs produce only now and then
@pytest.mark.parametrize(
    "reply",
    [
        refusal(),
        text('{"sentiment": "mixed", "stars": 3, "summ', "max_tokens"),
        # breaks le=5, which the SDK checks on our side
        json_reply(GOOD | {"stars": 9}),
        json_reply(GOOD | {"sentiment": "angry"}),
    ],
    ids=["refusal", "cut off", "stars out of range", "unknown sentiment"],
)
def test_bad_replies_become_review_errors(reply: dict) -> None:
    with pytest.raises(ReviewError):
        summarise(FakeClaude([reply]).client(), "Meh.", "Speaker")


def test_rate_limits_are_retried_by_the_sdk() -> None:
    fake = FakeClaude([HTTPError(429, {"retry-after-ms": "1"}), json_reply(GOOD)])
    assert summarise(fake.client(max_retries=2), "Fine.", "Speaker").stars == 3
    assert len(fake.requests) == 2


def test_persistent_errors_become_review_errors() -> None:
    fake = FakeClaude([HTTPError(500)])
    with pytest.raises(ReviewError, match="API call failed"):
        summarise(fake.client(), "Fine.", "Speaker")


def test_the_fake_complains_about_unexpected_requests() -> None:
    fake = FakeClaude([])
    with pytest.raises(
        ReviewError
    ):  # the SDK wraps the AssertionError as a connection error
        summarise(fake.client(), "Fine.", "Speaker")
