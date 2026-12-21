"""Chapter 8.3: using a third-party package (rich) installed with `uv add rich`.

Run it:
    uv run chapters/ch08-modules-and-stdlib/03-installing-packages/main.py
"""

from importlib.metadata import PackageNotFoundError, version

from rich.console import Console
from rich.table import Table


def installed_version(package: str) -> str | None:
    try:
        return version(package)
    except PackageNotFoundError:
        return None


def package_table(packages: list[str]) -> Table:
    table = Table(title="Packages in this environment")
    table.add_column("Package", style="cyan")
    table.add_column("Version", justify="right")
    for name in packages:
        table.add_row(name, installed_version(name) or "[red]not installed[/red]")
    return table


def main() -> None:
    console = Console()
    console.print("[bold green]Hello from rich![/bold green] :snake:")
    console.print(package_table(["rich", "pytest", "ruff", "numpy"]))


if __name__ == "__main__":
    main()
