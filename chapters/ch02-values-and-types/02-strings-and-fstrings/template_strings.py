"""Chapter 2.2: template strings (t-strings), new in Python 3.14.

An f-string becomes text straight away. A t-string keeps the fixed text and the
inserted values apart, so code can check or escape the values first.

Run it:
    uv run chapters/ch02-values-and-types/02-strings-and-fstrings/template_strings.py
"""

from html import escape
from string.templatelib import Interpolation, Template


def safe_html(template: Template) -> str:
    """Join a t-string, HTML-escaping every inserted value but not the fixed text."""
    parts = []
    for part in template:
        if isinstance(part, Interpolation):
            parts.append(escape(str(part.value)))
        else:
            parts.append(part)
    return "".join(parts)


def main() -> None:
    comment = "<script>alert('hi')</script>"
    print(f"<p>{comment}</p>")  # dangerous if shown on a web page
    print(safe_html(t"<p>{comment}</p>"))  # inserted value is escaped


if __name__ == "__main__":
    main()
