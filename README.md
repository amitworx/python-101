# Python 101 — source code

Runnable examples for **Python 101 (2027 edition)** by Amit Sharma, a beginner-to-intermediate Python book that ends with building AI-powered tools.

Every chapter has its own folder under [`chapters/`](chapters/), and every topic inside a chapter has its own numbered subfolder, so the code matches the book section by section. See [TOC.md](TOC.md) for the full list.

The code from the YouTube series that follows the book is in [`videos/`](videos/), one folder per video.

## Requirements

- Python 3.14 or newer (examples are tested on 3.15; features that need 3.15 are marked in the code)
- [uv](https://docs.astral.sh/uv/) for environments and dependencies
- A normal laptop CPU. No GPU is needed.

## Quick start

```bash
git clone https://github.com/amitworx/python-101.git
cd python-101
uv sync
uv run chapters/ch01-workspace-setup/05-project-greeting-script/main.py
```

Run the tests and linter:

```bash
uv run pytest
uv run ruff check .
```

## Layout

```
chapters/
  ch01-workspace-setup/
    README.md               # what each topic folder contains
    01-why-python/
      main.py               # the example from the book
      test_main.py          # tests, where the topic has testable code
    ...
```

Chapters 21 to 24 call LLM APIs. Copy `.env.example` to `.env` and add your own keys there. `.env` is git-ignored; never commit keys.

## License

Code is released under the MIT License (see [LICENSE](LICENSE)). The book text is © Amit Sharma and is not covered by this license.
