"""Functions that tidy text."""


def clean(text: str) -> str:
    """Collapse whitespace and strip the ends."""
    return " ".join(text.split())


def slugify(title: str) -> str:
    kept = "".join(ch if ch.isalnum() else " " for ch in title.lower())
    return "-".join(kept.split())
