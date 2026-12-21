"""textkit: a small package of text helpers built in Chapter 8.

Importing the package gives you its most useful names directly:
    from textkit import clean, word_count
"""

from .cleaning import clean, slugify
from .stats import reading_time_minutes, word_count

__all__ = ["clean", "reading_time_minutes", "slugify", "word_count"]
__version__ = "0.1.0"
