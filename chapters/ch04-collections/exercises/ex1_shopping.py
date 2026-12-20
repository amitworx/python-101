"""Exercise 4.1: remove duplicates (ignoring case) and sort alphabetically."""


def tidy(items: list[str]) -> list[str]:
    seen: set[str] = set()
    result = []
    for item in items:
        key = item.strip().lower()
        if key and key not in seen:
            seen.add(key)
            result.append(key)
    return sorted(result)


if __name__ == "__main__":
    print(tidy(["Milk", "bread", " milk", "Eggs", "BREAD", ""]))
