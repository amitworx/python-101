"""Exercise 3.5: choose a difficulty level with match."""


def settings(level: str) -> tuple[int, int]:
    """Return (highest number, tries) for a difficulty level."""
    match level.strip().lower():
        case "easy" | "e":
            return 10, 5
        case "normal" | "n" | "":
            return 100, 7
        case "hard" | "h":
            return 1000, 10
        case other:
            raise ValueError(f"unknown level {other!r}")


if __name__ == "__main__":
    for level in ["easy", "", "HARD"]:
        print(f"{level or '(blank)':<8} -> {settings(level)}")
