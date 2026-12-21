"""The document assistant as an MCP server, so Claude Code, Claude Desktop or any MCP host can use it.

claude mcp add docs -- uv run --directory /path/to/python-101 chapters/ch24-local-models-agents-integration/07-capstone-document-assistant/mcp_server.py
"""

from functools import cache

from assistant import DocumentAssistant, make_assistant
from mcp.server import MCPServer

mcp = MCPServer(
    "document-assistant",
    instructions="Answers questions about the user's document folder, with sources.",
)


@cache
def assistant() -> DocumentAssistant:
    return make_assistant()  # built on first use, then reused


@mcp.tool()
def list_documents() -> list[str]:
    """List the documents the assistant can search."""
    return assistant().documents()


@mcp.tool()
def search_documents(query: str, limit: int = 5) -> list[dict[str, str | float]]:
    """Find the passages most relevant to a query, with their source. Use it to read the
    documents yourself; use ask_documents for a ready-made answer."""
    hits = assistant().store.search(query, k=limit, min_score=0.1)
    return [
        {
            "source": h.chunk.source,
            "heading": h.chunk.heading,
            "text": h.chunk.text,
            "score": round(h.score, 3),
        }
        for h in hits
    ]


@mcp.tool()
def ask_documents(question: str) -> dict[str, object]:
    """Answer a question from the documents, with numbered citations."""
    result = assistant().ask(question)
    return {"answer": result.answer, "citations": [vars(c) for c in result.citations]}


if __name__ == "__main__":
    mcp.run()
