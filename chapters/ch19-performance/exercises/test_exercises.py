import importlib.util
import sys
from pathlib import Path
from types import ModuleType

HERE = Path(__file__).parent


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"ch19_{name}", HERE / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_ex1() -> None:
    ex1 = load("ex1_string_building")
    assert (
        ex1.with_plus(3)
        == ex1.with_join(3)
        == ex1.with_stringio(3)
        == "line 0\nline 1\nline 2\n"
    )
    times = ex1.compare(n=500, repeat=2, number=2)
    assert set(times) == {"with_plus", "with_join", "with_stringio"}
    assert all(t > 0 for t in times.values())


def test_ex2() -> None:
    ex2 = load("ex2_anagrams")
    words = ["listen", "google", "silent", "enlist", "banana", "gogole"]
    expected = [["listen", "silent", "enlist"], ["google", "gogole"], ["banana"]]
    assert ex2.groups_slow(words) == ex2.groups_fast(words) == expected


def test_ex3() -> None:
    ex3 = load("ex3_two_sum")
    prices = [499, 250, 120, 380, 750]
    assert (
        ex3.two_sum_pairs(prices, 870) == ex3.two_sum(prices, 870) == (2, 4)
    )  # 120 + 750
    assert ex3.two_sum(prices, 10) is None
    assert ex3.two_sum([5, 5], 10) == (0, 1)


def test_ex4() -> None:
    ex4 = load("ex4_ttl_cache")
    now = [0.0]
    calls: list[str] = []

    @ex4.ttl_cache(60, clock=lambda: now[0])
    def rate(currency: str) -> float:
        calls.append(currency)
        return 0.0118

    rate("USD")
    rate("USD")
    now[0] = 59.9
    rate("USD")
    assert calls == ["USD"]
    now[0] = 60.0
    rate("USD")
    assert calls == ["USD", "USD"]
    assert rate.__name__ == "rate"


def test_ex5(tmp_path: Path) -> None:
    ex5 = load("ex5_top_words")
    text = tmp_path / "text.txt"
    text.write_text(
        "The cat and the dog.\nThe dog's bowl, and THE cat!\n", encoding="utf-8"
    )
    assert ex5.top_words(text, 3) == [("the", 4), ("cat", 2), ("and", 2)]
    counts = {"the": 4, "cat": 2, "and": 2, "dog": 1}
    assert ex5.top_words_heap(counts, 2) == [("the", 4), ("cat", 2)]
