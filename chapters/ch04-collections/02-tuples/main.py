"""Chapter 4.2: tuples and unpacking.

Run it:
    uv run chapters/ch04-collections/02-tuples/main.py
"""

JAIPUR = (26.9124, 75.7873)  # a fixed pair: latitude, longitude


def min_max_avg(values: list[float]) -> tuple[float, float, float]:
    """Return several results at once as a tuple."""
    return min(values), max(values), sum(values) / len(values)


def first_and_rest(items: list[str]) -> tuple[str, list[str]]:
    first, *rest = items  # star-unpacking collects the remainder
    return first, rest


def main() -> None:
    lat, lon = JAIPUR  # unpacking
    print(f"Jaipur is at {lat}°N, {lon}°E")

    low, high, avg = min_max_avg([31.5, 35.0, 28.25, 40.0])
    print(f"low={low} high={high} avg={avg:.2f}")

    head, tail = first_and_rest(["boarding", "row 12", "seat C"])
    print("head:", head, "| tail:", tail)

    single = ("only",)  # the comma makes a tuple, not the brackets
    print(type(single).__name__, str.__name__)

    # Tuples can be dictionary keys because they cannot change.
    distances_km = {("Jaipur", "Delhi"): 281, ("Jaipur", "Agra"): 239}
    print("Jaipur to Agra:", distances_km[("Jaipur", "Agra")], "km")

    point = (3, 4)
    try:
        point[0] = 10  # type: ignore[index]
    except TypeError as error:
        print("TypeError:", error)


if __name__ == "__main__":
    main()
