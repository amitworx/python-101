"""Exercise 5.4: any number of values, with an optional keyword setting."""


def stats(*values: float, places: int = 2) -> dict[str, float]:
    if not values:
        raise ValueError("stats() needs at least one value")
    mean = sum(values) / len(values)
    return {"min": min(values), "max": max(values), "mean": round(mean, places)}


if __name__ == "__main__":
    print(stats(3, 1, 4, 1, 5, 9, 2, 6))
    print(stats(*[10, 20, 25], places=0))
