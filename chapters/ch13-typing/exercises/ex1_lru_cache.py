"""Exercise 13.1: a generic LRU cache class, clean under mypy --strict."""

from collections import OrderedDict


class LRUCache[K, V]:
    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self.capacity = capacity
        self._data: OrderedDict[K, V] = OrderedDict()

    def get(self, key: K) -> V | None:
        if key not in self._data:
            return None
        self._data.move_to_end(key)
        return self._data[key]

    def put(self, key: K, value: V) -> None:
        self._data[key] = value
        self._data.move_to_end(key)
        if len(self._data) > self.capacity:
            self._data.popitem(last=False)

    def __len__(self) -> int:
        return len(self._data)


if __name__ == "__main__":
    cache: LRUCache[str, float] = LRUCache(2)
    cache.put("USD", 83.2)
    cache.put("EUR", 90.1)
    cache.get("USD")
    cache.put("GBP", 105.4)  # evicts EUR, the least recently used
    print(cache.get("EUR"), cache.get("USD"), len(cache))
