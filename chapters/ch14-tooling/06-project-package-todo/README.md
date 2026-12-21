# py101-todo

A tiny command-line to-do list. It's the packaging project from Chapter 14 of
*Python 101*: a `src` layout, a `pyproject.toml`, a console command, tests, strict
typing and a wheel you can install anywhere.

```bash
uv run todo add "Write chapter 14" --priority high
uv run todo add "Buy milk" --tag home
uv run todo list
uv run todo done 1
```

Tasks are saved to `~/.py101-todo.json`, or to the file named in the
`PY101_TODO_FILE` environment variable.
