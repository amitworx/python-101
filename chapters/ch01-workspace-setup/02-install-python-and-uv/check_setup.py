"""Chapter 1.2: check that your Python and uv installation is ready for this book.

Run it:
    uv run chapters/ch01-workspace-setup/02-install-python-and-uv/check_setup.py
"""

import platform
import shutil
import sys

MINIMUM = (3, 14)


def python_is_new_enough(version: tuple[int, ...] = sys.version_info[:2]) -> bool:
    """True when the running Python is at least the version this book needs."""
    return tuple(version[:2]) >= MINIMUM


def find_uv() -> str | None:
    """Return the full path of the uv program, or None if it is not on PATH."""
    return shutil.which("uv")


def main() -> None:
    print(f"Python version : {platform.python_version()}")
    print(f"Python program : {sys.executable}")
    print(f"Operating system: {platform.system()} {platform.release()}")

    if python_is_new_enough():
        print("OK  Python is 3.14 or newer.")
    else:
        print("FIX Install a newer Python with: uv python install 3.15")

    uv_path = find_uv()
    if uv_path:
        print(f"OK  uv found at {uv_path}")
    else:
        print("FIX uv not found. See Chapter 1.2 for the install command.")


if __name__ == "__main__":
    main()
