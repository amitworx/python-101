"""Exercise 19.2: group anagrams, slowly and then quickly."""


def groups_slow(words: list[str]) -> list[list[str]]:
    """O(n²): compare every word with the first word of every group."""
    groups: list[list[str]] = []
    for word in words:
        for group in groups:
            if sorted(group[0]) == sorted(word):
                group.append(word)
                break
        else:
            groups.append([word])
    return groups


def groups_fast(words: list[str]) -> list[list[str]]:
    """O(n): words with the same sorted letters share a dictionary key."""
    by_key: dict[str, list[str]] = {}
    for word in words:
        by_key.setdefault("".join(sorted(word)), []).append(word)
    return list(
        by_key.values()
    )  # dicts keep insertion order, so the result matches groups_slow
