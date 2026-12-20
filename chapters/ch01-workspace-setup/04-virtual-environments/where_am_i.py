"""Chapter 1.4: are you inside a virtual environment?

Compare these two commands:
    python  chapters/ch01-workspace-setup/04-virtual-environments/where_am_i.py
    uv run  chapters/ch01-workspace-setup/04-virtual-environments/where_am_i.py
The first may use your global Python; the second always uses the project's .venv.
"""

import sys


def in_virtual_environment(
    prefix: str = sys.prefix, base_prefix: str = sys.base_prefix
) -> bool:
    """A virtual environment has its own prefix, different from the base install."""
    return prefix != base_prefix


def main() -> None:
    print(f"Running Python from: {sys.prefix}")
    print(f"Base installation : {sys.base_prefix}")
    if in_virtual_environment():
        print("You are inside a virtual environment.")
        print("Packages you add stay in this project.")
    else:
        print("You are using the global Python.")
        print("Use 'uv run' to work inside the project.")


if __name__ == "__main__":
    main()
