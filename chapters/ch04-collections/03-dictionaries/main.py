"""Chapter 4.3: dictionaries — look things up by key.

Run it:
    uv run chapters/ch04-collections/03-dictionaries/main.py
"""


def count_items(items: list[str]) -> dict[str, int]:
    """The counting pattern with dict.get."""
    counts: dict[str, int] = {}
    for item in items:
        counts[item] = counts.get(item, 0) + 1
    return counts


def group_by_first_letter(words: list[str]) -> dict[str, list[str]]:
    """The grouping pattern with dict.setdefault."""
    groups: dict[str, list[str]] = {}
    for word in words:
        groups.setdefault(word[0].lower(), []).append(word)
    return groups


def merge_settings(
    defaults: dict[str, object], user: dict[str, object]
) -> dict[str, object]:
    """The | operator merges; values on the right win."""
    return defaults | user


def main() -> None:
    capitals = {"Rajasthan": "Jaipur", "Kerala": "Thiruvananthapuram"}
    capitals["Goa"] = "Panaji"  # add or update
    print(capitals["Rajasthan"])
    print(capitals.get("Punjab", "unknown"))  # safe lookup with a default
    print("Goa" in capitals, len(capitals))

    for state, capital in capitals.items():
        print(f"{state:<10} -> {capital}")

    del capitals["Goa"]
    print(list(capitals.keys()), list(capitals.values()))

    print(count_items(["tea", "coffee", "tea", "water", "tea"]))
    print(group_by_first_letter(["Apple", "avocado", "Banana", "blueberry", "cherry"]))
    defaults = {"theme": "light", "font_size": 14}
    print(merge_settings(defaults, {"theme": "dark"}))

    # A nested dictionary, like JSON from an API.
    student = {
        "name": "Asha",
        "marks": {"maths": 91, "science": 88},
        "tags": ["topper"],
    }
    print(student["marks"]["maths"], student["tags"][0])


if __name__ == "__main__":
    main()
