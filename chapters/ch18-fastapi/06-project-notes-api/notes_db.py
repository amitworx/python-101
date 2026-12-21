"""Storage: every SQL statement lives here, so routes never see SQL."""

import json
import sqlite3
from datetime import UTC, datetime
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS notes (
    id         INTEGER PRIMARY KEY,
    title      TEXT NOT NULL,
    body       TEXT NOT NULL DEFAULT '',
    tags       TEXT NOT NULL DEFAULT '[]',   -- a JSON list
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _to_dict(row: sqlite3.Row) -> dict[str, Any]:
    note = dict(row)
    note["tags"] = json.loads(note["tags"])
    return note


class NoteRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    def add(self, title: str, body: str, tags: list[str]) -> dict[str, Any]:
        now = _now()
        with self.conn:
            cursor = self.conn.execute(
                "INSERT INTO notes (title, body, tags, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (title, body, json.dumps(tags), now, now),
            )
        assert cursor.lastrowid is not None
        note = self.get(cursor.lastrowid)
        assert note is not None
        return note

    def get(self, note_id: int) -> dict[str, Any] | None:
        row = self.conn.execute(
            "SELECT * FROM notes WHERE id = ?", (note_id,)
        ).fetchone()
        return _to_dict(row) if row else None

    def search(
        self,
        *,
        q: str | None = None,
        tag: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[int, list[dict[str, Any]]]:
        where, params = ["1 = 1"], []
        if q:
            where.append("(title LIKE ? OR body LIKE ?)")
            params += [f"%{q}%", f"%{q}%"]
        if tag:
            where.append("EXISTS (SELECT 1 FROM json_each(notes.tags) WHERE value = ?)")
            params.append(tag.lower())
        # Only fixed text from this code is joined; client values stay in params.
        condition = " AND ".join(where)
        total = self.conn.execute(
            f"SELECT COUNT(*) FROM notes WHERE {condition}", params
        ).fetchone()[0]
        rows = self.conn.execute(
            f"SELECT * FROM notes WHERE {condition} ORDER BY updated_at DESC, id DESC LIMIT ? OFFSET ?",
            [*params, limit, offset],
        ).fetchall()
        return total, [_to_dict(r) for r in rows]

    def update(self, note_id: int, changes: dict[str, Any]) -> dict[str, Any] | None:
        if self.get(note_id) is None:
            return None
        if changes:
            allowed = {"title", "body", "tags"}
            assert set(changes) <= allowed  # column names never come from the client
            values = {
                k: json.dumps(v) if k == "tags" else v for k, v in changes.items()
            }
            assignments = ", ".join(f"{column} = ?" for column in values)
            with self.conn:
                self.conn.execute(
                    f"UPDATE notes SET {assignments}, updated_at = ? WHERE id = ?",
                    [*values.values(), _now(), note_id],
                )
        return self.get(note_id)

    def delete(self, note_id: int) -> bool:
        with self.conn:
            return (
                self.conn.execute("DELETE FROM notes WHERE id = ?", (note_id,)).rowcount
                == 1
            )

    def tag_counts(self) -> dict[str, int]:
        rows = self.conn.execute(
            "SELECT value AS tag, COUNT(*) AS n FROM notes, json_each(notes.tags) GROUP BY value ORDER BY n DESC, tag"
        )
        return {r["tag"]: r["n"] for r in rows}
