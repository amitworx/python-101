"""Chapter 14.4: build the Chapter 14 package and look inside the wheel.

A wheel is just a zip file with your code plus a .dist-info folder of metadata.

Run it:
    uv run chapters/ch14-tooling/04-publishing-to-pypi/inspect_wheel.py
"""

import subprocess
import sys
import tempfile
import zipfile
from email.parser import Parser
from pathlib import Path

PROJECT = Path(__file__).parents[1] / "06-project-package-todo"


def build(project: Path, out_dir: Path) -> list[Path]:
    subprocess.run(
        ["uv", "build", "--out-dir", str(out_dir), "--quiet"],
        cwd=project,
        check=True,
    )
    return sorted(p for p in out_dir.iterdir() if p.suffix in {".whl", ".gz"})


def wheel_files(wheel: Path) -> list[str]:
    with zipfile.ZipFile(wheel) as archive:
        return archive.namelist()


def wheel_metadata(wheel: Path) -> dict[str, list[str]]:
    with zipfile.ZipFile(wheel) as archive:
        name = next(n for n in archive.namelist() if n.endswith(".dist-info/METADATA"))
        message = Parser().parsestr(archive.read(name).decode("utf-8"))
    fields: dict[str, list[str]] = {}
    for key, value in message.items():
        fields.setdefault(key, []).append(value)
    return fields


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        built = build(PROJECT, Path(folder))
        print("Built:", ", ".join(p.name for p in built))
        wheel = next(p for p in built if p.suffix == ".whl")
        print("\nInside the wheel:")
        for name in wheel_files(wheel):
            print("  " + name)
        meta = wheel_metadata(wheel)
        print("\nMetadata:")
        for key in (
            "Name",
            "Version",
            "Summary",
            "Requires-Python",
            "License-Expression",
        ):
            print(f"  {key}: {meta.get(key, ['-'])[0]}")


if __name__ == "__main__":
    if sys.platform == "emscripten":
        raise SystemExit("needs a real operating system")
    main()
