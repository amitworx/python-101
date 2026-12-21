# Generators (my notes)

- A generator function contains `yield`. Calling it doesn't run the body: it returns a generator object.
- Each `next()` runs the body until the next `yield`, hands back that value, and pauses.
- When the function ends, the generator raises `StopIteration`; a `for` loop handles this for you.
- Generators are lazy: they produce one value at a time, so they use almost no memory.
  Example: `(n * n for n in range(1_000_000))` is a generator expression; `sys.getsizeof` says about 200 bytes.
- A generator can be consumed only once. To go through the values again, create a new one.
- `yield from other` hands back every value from another iterable.
- Pipelines: chain generators (read lines -> parse -> filter -> count) so a huge log file is processed line by line.
- Common mistake: calling `len()` on a generator. It has no length; convert with `list()` only if it fits in memory.
