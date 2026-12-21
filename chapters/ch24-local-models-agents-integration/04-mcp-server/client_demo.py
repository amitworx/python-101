"""Chapter 24.4: connect to the MCP server as a client, and let Claude use its tools.

Run it (starts the server as a subprocess; set ANTHROPIC_API_KEY to let Claude use it):
    uv run chapters/ch24-local-models-agents-integration/04-mcp-server/client_demo.py
"""

import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any

import anthropic
from mcp import Client, StdioServerParameters

MODEL = "claude-opus-5-5"
SERVER = StdioServerParameters(
    command=sys.executable, args=[str(Path(__file__).parent / "notes_server.py")]
)


async def tools_for_claude(client: Client) -> list[dict[str, Any]]:
    """MCP tools already have a name, a description and a JSON Schema: exactly what Claude needs."""
    listing = await client.list_tools()
    return [
        {
            "name": t.name,
            "description": t.description or "",
            "input_schema": t.input_schema,
        }
        for t in listing.tools
    ]


async def call_for_claude(
    client: Client, name: str, args: dict[str, Any]
) -> tuple[str, bool]:
    result = await client.call_tool(name, args)
    if result.structured_content is not None:
        text = json.dumps(result.structured_content, ensure_ascii=False)
    else:
        text = "\n".join(c.text for c in result.content if c.type == "text")
    return text, result.is_error


async def ask(
    claude: anthropic.AsyncAnthropic, client: Client, question: str, max_steps: int = 6
) -> str:
    """The tool loop from Chapter 22, with MCP tools in place of Python functions."""
    tools = await tools_for_claude(client)
    messages: list[Any] = [{"role": "user", "content": question}]
    for _ in range(max_steps):
        response = await claude.messages.create(
            model=MODEL, max_tokens=4096, tools=tools, messages=messages
        )
        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")
        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in response.content:
            if block.type == "tool_use":
                text, is_error = await call_for_claude(client, block.name, block.input)
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": text,
                        "is_error": is_error,
                    }
                )
        messages.append({"role": "user", "content": results})
    return "Stopped: too many steps."


async def main() -> None:
    async with Client(SERVER) as client:
        print(f"Connected to {client.server_info.name}: {client.instructions}")
        for tool in await tools_for_claude(client):
            print(f"  tool {tool['name']}: {tool['description'].splitlines()[0]}")
        print(
            "\nsearch_notes('lazy') ->",
            (await call_for_claude(client, "search_notes", {"query": "lazy"}))[0],
        )
        text, is_error = await call_for_claude(
            client, "add_note", {"name": "../escape", "text": "x"}
        )
        print(f"add_note('../escape') -> {text} (is_error={is_error})")
        resource = await client.read_resource("notes://async")
        print("\nnotes://async ->", resource.contents[0].text.splitlines()[0])
        if os.environ.get("ANTHROPIC_API_KEY"):
            answer = await ask(
                anthropic.AsyncAnthropic(),
                client,
                "What do my notes say about generators?",
            )
            print("\nClaude:", answer)


if __name__ == "__main__":
    asyncio.run(main())
