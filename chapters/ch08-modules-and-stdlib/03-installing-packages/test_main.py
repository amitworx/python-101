from main import installed_version, package_table
from rich.console import Console


def test_installed_version():
    assert installed_version("rich") is not None
    assert installed_version("surely-not-a-real-package-xyz") is None


def test_table_renders():
    console = Console(record=True, width=60)
    console.print(package_table(["rich", "surely-not-a-real-package-xyz"]))
    text = console.export_text()
    assert "rich" in text
    assert "not installed" in text
