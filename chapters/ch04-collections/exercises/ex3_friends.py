"""Exercise 4.3: friends in common and friend suggestions with sets."""


def in_common(a: set[str], b: set[str]) -> set[str]:
    return a & b


def suggestions(me: str, friends: dict[str, set[str]]) -> set[str]:
    """Friends of my friends who are not already my friends (and not me)."""
    mine = friends[me]
    result: set[str] = set()
    for friend in mine:
        result |= friends.get(friend, set())
    return result - mine - {me}


if __name__ == "__main__":
    network = {
        "amit": {"ravi", "asha"},
        "ravi": {"amit", "meera"},
        "asha": {"amit", "kabir"},
    }
    print(in_common(network["ravi"], network["asha"]))
    print(sorted(suggestions("amit", network)))
