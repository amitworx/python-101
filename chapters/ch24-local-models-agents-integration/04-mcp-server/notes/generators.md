# Generators

A generator function uses `yield` instead of `return`. Calling it returns a generator object; nothing runs until you ask for the first value.

Generators are lazy: they produce one value at a time, so they can process files far bigger than memory.

`yield from other()` passes along every value from another generator.
