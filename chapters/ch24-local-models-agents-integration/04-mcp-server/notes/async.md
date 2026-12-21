# Async

`async def` defines a coroutine. `await` pauses it until a result is ready, letting other tasks run meanwhile.

Async helps when a program waits on the network; it doesn't make calculations faster.

`asyncio.TaskGroup` runs tasks together and cancels the rest if one fails.
