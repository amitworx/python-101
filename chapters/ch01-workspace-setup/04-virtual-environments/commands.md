# Chapter 1.4: uv project commands

Run these in a terminal, in an empty folder of your choice (not inside this repo).

| Step | Command | What it does |
| --- | --- | --- |
| 1 | `uv init hello-project` | Creates a folder with `pyproject.toml`, `main.py`, `.python-version`, `README.md` and a Git repo |
| 2 | `cd hello-project` | Moves into it |
| 3 | `uv run main.py` | Creates `.venv` on first use, then runs the script inside it |
| 4 | `uv add rich` | Installs a package into `.venv` and records it in `pyproject.toml` and `uv.lock` |
| 5 | `uv remove rich` | Removes it again |
| 6 | `uv sync` | Rebuilds `.venv` to match `uv.lock` exactly, for example after cloning |
| 7 | `uv python pin 3.15` | Records which Python this project uses in `.python-version` |
