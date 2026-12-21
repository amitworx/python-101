"""Chapter 24.4: an MCP server that gives any AI assistant access to your study notes.

Run it over stdio (an MCP host such as Claude Code or Claude Desktop starts it for you):
    uv run chapters/ch24-local-models-agents-integration/04-mcp-server/notes_server.py
Try it in the MCP Inspector:
    uv run mcp dev chapters/ch24-local-models-agents-integration/04-mcp-server/notes_server.py
"""

import os
import re
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

NOTES = Path(os.environ.get("NOTES_DIR", Path(__file__).parent / "notes"))

mcp = MCPServer(
    "study-notes",
    instructions="Search and read the user's Python study notes. Notes are Markdown files.",
)


def note_path(name: str) -> Path:
    """Note names are simple words, so a name can never point outside the notes folder."""
    if not re.fullmatch(r"[a-z0-9-]{1,40}", name):
        raise ToolError(
            f"Invalid note name {name!r}: use lower-case letters, digits and hyphens."
        )
    return NOTES / f"{name}.md"


@mcp.tool()
def list_notes() -> list[str]:
    """List the names of all notes. Call this first to see which topics are covered."""
    return sorted(p.stem for p in NOTES.glob("*.md"))


@mcp.tool()
def search_notes(query: str, limit: int = 5) -> list[dict[str, str]]:
    """Find paragraphs in the notes that mention every word of the query (case is ignored).

    Use this to answer questions about what the user has written down.
    """
    words = query.lower().split()
    found = []
    for path in sorted(NOTES.glob("*.md")):
        for paragraph in path.read_text(encoding="utf-8").split("\n\n"):
            if words and all(w in paragraph.lower() for w in words):
                found.append({"note": path.stem, "text": paragraph.strip()})
    return found[:limit]


@mcp.tool()
def add_note(name: str, text: str) -> str:
    """Create a new note. Only when the user asks to save something; never overwrite a note."""
    path = note_path(name)
    if path.exists():
        raise ToolError(f"A note called {name!r} already exists.")
    path.write_text(text.strip() + "\n", encoding="utf-8")
    return f"Saved note {name!r} ({len(text)} characters)."


@mcp.resource("notes://{name}")
def read_note(name: str) -> str:
    """The full text of one note."""
    path = note_path(name)
    if not path.exists():
        raise ToolError(f"No note called {name!r}.")
    return path.read_text(encoding="utf-8")


@mcp.prompt()
def quiz(topic: str, questions: int = 3) -> str:
    """Quiz me on a topic from my notes."""
    return (
        f"Use the search_notes tool to find what my notes say about {topic}. "
        f"Then ask me {questions} short questions on it, one at a time, and wait for each answer."
    )


if __name__ == "__main__":
    mcp.run()  # stdio: read requests on standard input, write responses to standard output
