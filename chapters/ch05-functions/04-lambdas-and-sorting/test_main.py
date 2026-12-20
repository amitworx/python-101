from main import PRODUCTS, apply_twice, best_rated, cheapest_first, names_by_length


def test_apply_twice():
    assert apply_twice(lambda x: x + 10, 1) == 21


def test_sorting_with_keys():
    assert cheapest_first(PRODUCTS) == ["Mouse", "Keyboard", "Webcam", "Monitor"]
    assert best_rated(PRODUCTS) == ["Mouse", "Keyboard", "Monitor", "Webcam"]


def test_sort_is_stable():
    assert names_by_length(["Meera", "Al", "Kabir", "Jo"]) == [
        "Al",
        "Jo",
        "Meera",
        "Kabir",
    ]


def test_case_insensitive_sort():
    assert sorted(["b", "A", "c"], key=str.lower) == ["A", "b", "c"]
