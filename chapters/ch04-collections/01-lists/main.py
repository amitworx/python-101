"""Chapter 4.1: lists — ordered, changeable collections.

Run it:
    uv run chapters/ch04-collections/01-lists/main.py
"""


def add_task(tasks: list[str], task: str) -> None:
    """Change the list in place (and return None, like list.append)."""
    if task not in tasks:
        tasks.append(task)


def top_n(scores: list[int], n: int) -> list[int]:
    """Highest n scores, best first, without changing the original list."""
    return sorted(scores, reverse=True)[:n]


def chunk(items: list[str], size: int) -> list[list[str]]:
    """Split a list into pieces of `size` items (the last may be shorter)."""
    return [items[i : i + size] for i in range(0, len(items), size)]


def main() -> None:
    fruits = ["mango", "apple", "banana"]
    fruits.append("guava")  # add to the end
    fruits.insert(0, "kiwi")  # add at a position
    print(fruits)
    print("first:", fruits[0], "last:", fruits[-1], "middle:", fruits[1:4])
    print("every second:", fruits[::2], "reversed:", fruits[::-1])

    fruits[1] = "papaya"  # replace an item
    removed = fruits.pop()  # remove and return the last item
    fruits.remove("banana")  # remove by value
    print(fruits, "| popped:", removed)
    print(
        "'kiwi' in fruits?", "kiwi" in fruits, "| index of kiwi:", fruits.index("kiwi")
    )

    numbers = [42, 7, 19, 88, 3]
    print("sorted copy:", sorted(numbers), "original:", numbers)
    numbers.sort()  # sorts in place, returns None
    print("after sort():", numbers)
    print("len, min, max, sum:", len(numbers), min(numbers), max(numbers), sum(numbers))

    tasks = ["email Ravi"]
    add_task(tasks, "pay bills")
    add_task(tasks, "pay bills")
    print("tasks:", tasks)
    print("top 3:", top_n([55, 91, 78, 99, 62], 3))
    print("chunks:", chunk(["a", "b", "c", "d", "e"], 2))

    grid = [[0] * 3 for _ in range(2)]  # a list of lists
    grid[0][1] = 5
    print("grid:", grid)


if __name__ == "__main__":
    main()
