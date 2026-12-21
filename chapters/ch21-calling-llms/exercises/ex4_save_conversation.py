"""Exercise 21.4: save a conversation to JSON and carry on later."""

import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path


@dataclass
class SavedConversation:
    model: str
    system: str
    messages: list[dict[str, str]] = field(default_factory=list)
    saved_at: str = ""

    def save(self, path: Path) -> None:
        self.saved_at = datetime.now(UTC).isoformat(timespec="seconds")
        path.write_text(
            json.dumps(asdict(self), ensure_ascii=False, indent=2), encoding="utf-8"
        )

    @classmethod
    def load(cls, path: Path) -> SavedConversation:
        data = json.loads(path.read_text(encoding="utf-8"))
        roles = [m["role"] for m in data["messages"]]
        if any(r not in {"user", "assistant"} for r in roles) or (
            roles and roles[0] != "user"
        ):
            raise ValueError("not a valid conversation file")
        return cls(**data)
