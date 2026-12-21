# Decorators

A decorator is a function that takes a function and returns a new one, usually adding behaviour around it, such as timing or caching.

`@functools.cache` remembers results, so a slow pure function runs once per argument.

Use `functools.wraps` inside your own decorators to keep the original function's name and docstring.
