"""Chapter 8.2: using our own package.

Run it:
    uv run chapters/ch08-modules-and-stdlib/02-making-a-package/use_textkit.py
"""

import textkit
from textkit import clean, reading_time_minutes
from textkit.cleaning import slugify

ARTICLE = "  Python   is a great first language.  " * 120

if __name__ == "__main__":
    print("textkit version", textkit.__version__)
    print(repr(clean("  lots   of   space  ")))
    print(slugify("Modules & Packages, Explained"))
    print("words:", textkit.word_count(ARTICLE))
    print("reading time:", reading_time_minutes(ARTICLE), "min")
