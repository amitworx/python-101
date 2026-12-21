"""Exercise 21.2: translate many sentences concurrently, at most `limit` requests at a time."""

import asyncio

import anthropic


async def translate(
    client: anthropic.AsyncAnthropic, text: str, language: str, gate: asyncio.Semaphore
) -> str:
    async with gate:
        response = await client.messages.create(
            model="claude-opus-5-5",
            max_tokens=1024,
            system=f"Translate the user's text into {language}. Reply with the translation only.",
            messages=[{"role": "user", "content": text}],
        )
    return "".join(b.text for b in response.content if b.type == "text")


async def translate_all(
    client: anthropic.AsyncAnthropic, texts: list[str], language: str, limit: int = 4
) -> list[str]:
    # Chapter 16: don't send hundreds of requests at once
    gate = asyncio.Semaphore(limit)
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(translate(client, t, language, gate)) for t in texts]
    return [t.result() for t in tasks]  # same order as the input
