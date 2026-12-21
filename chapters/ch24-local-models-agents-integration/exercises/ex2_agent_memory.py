"""Exercise 2: long-term memory for an agent: two tools backed by a JSON file."""

import json
from datetime import date
from pathlib import Path
from typing import Any

from anthropic import beta_tool
from anthropic.lib.tools import BetaFunctionTool


def memory_tools(path: Path, today: date) -> list[BetaFunctionTool[Any]]:
    def load() -> list[dict[str, str]]:
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []

    @beta_tool
    def remember(fact: str) -> str:
        """Save a fact about the user for future conversations, such as a preference.

        Args:
            fact: One short sentence.
        """
        facts = load()
        if any(f["fact"].lower() == fact.lower() for f in facts):
            return "Already remembered."
        facts.append({"fact": fact, "saved": today.isoformat()})
        path.write_text(
            json.dumps(facts, ensure_ascii=False, indent=1), encoding="utf-8"
        )
        return f"Remembered ({len(facts)} facts saved)."

    @beta_tool
    def recall(topic: str = "") -> str:
        """Look up saved facts about the user. Call this at the start of a conversation.

        Args:
            topic: Only facts mentioning this word; leave empty for all.
        """
        facts = [f for f in load() if topic.lower() in f["fact"].lower()]
        return (
            "\n".join(f"- {f['fact']} (saved {f['saved']})" for f in facts)
            or "Nothing saved yet."
        )

    return [remember, recall]
