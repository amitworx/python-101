"""Chapter 14.1: look inside a real project — its layout and its pyproject.toml.

Run it:
    uv run chapters/ch14-tooling/01-src-layout-and-pyproject/main.py
"""

import tomllib
from pathlib import Path

PROJECT = Path(__file__).parents[1] / "06-project-package-todo"
SKIP = {"__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache", ".venv"}


def tree(folder: Path, prefix: str = "") -> list[str]:
    """Draw a folder like the `tree` command does."""
    entries = sorted(
        (p for p in folder.iterdir() if p.name not in SKIP),
        key=lambda p: (p.is_file(), p.name),
    )
    lines = []
    for index, path in enumerate(entries):
        last = index == len(entries) - 1
        lines.append(f"{prefix}{'└── ' if last else '├── '}{path.name}")
        if path.is_dir():
            lines += tree(path, prefix + ("    " if last else "│   "))
    return lines


def read_pyproject(folder: Path) -> dict:
    with (folder / "pyproject.toml").open("rb") as file:  # tomllib needs binary mode
        return tomllib.load(file)


def summary(config: dict) -> list[str]:
    project = config["project"]
    return [
        f"name:            {project['name']} {project['version']}",
        f"python:          {project['requires-python']}",
        f"dependencies:    {project['dependencies'] or 'none'}",
        f"commands:        {', '.join(f'{k} -> {v}' for k, v in project['scripts'].items())}",
        f"build backend:   {config['build-system']['build-backend']}",
        f"tool settings:   {', '.join(config['tool'])}",
    ]


def main() -> None:
    print(PROJECT.name)
    print("\n".join(tree(PROJECT)))
    print()
    print("\n".join(summary(read_pyproject(PROJECT))))


if __name__ == "__main__":
    main()
