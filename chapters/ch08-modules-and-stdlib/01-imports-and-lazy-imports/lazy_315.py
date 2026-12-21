"""Chapter 8.1: explicit lazy imports (Python 3.15+, PEP 810).

`lazy import x` creates the name `x` now, but only loads the module the first
time you actually use it. Programs start faster when some imports are only
needed occasionally (a big AI library used by one command, for example).

Run it (needs Python 3.15 or newer):
    uv run chapters/ch08-modules-and-stdlib/01-imports-and-lazy-imports/lazy_315.py
"""

import sys

lazy import wave  # a standard-library module this program rarely needs


def wave_loaded() -> bool:
    return "wave" in sys.modules


def use_wave() -> str:
    return wave.Error.__name__  # first real use: the module loads here


def main() -> None:
    print("loaded before use?", wave_loaded())
    print("using it:", use_wave())
    print("loaded after use?", wave_loaded())


if __name__ == "__main__":
    main()
