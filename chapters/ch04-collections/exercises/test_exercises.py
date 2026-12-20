from ex1_shopping import tidy
from ex2_invert import invert
from ex3_friends import in_common, suggestions
from ex4_transpose import transpose, transpose_zip
from ex5_min_length import long_words


def test_tidy():
    assert tidy(["Milk", "bread", " milk", "Eggs", "BREAD", ""]) == [
        "bread",
        "eggs",
        "milk",
    ]


def test_invert():
    assert invert({"A": "Red", "B": "Blue", "C": "Red"}) == {
        "Red": ["A", "C"],
        "Blue": ["B"],
    }


def test_friends():
    net = {
        "amit": {"ravi", "asha"},
        "ravi": {"amit", "meera"},
        "asha": {"amit", "kabir"},
    }
    assert in_common(net["ravi"], net["asha"]) == {"amit"}
    assert suggestions("amit", net) == {"meera", "kabir"}


def test_transpose():
    rows = [[1, 2, 3], [4, 5, 6]]
    assert transpose(rows) == [[1, 4], [2, 5], [3, 6]]
    assert transpose_zip(rows) == transpose(rows)
    assert transpose([]) == []


def test_long_words():
    assert long_words("tiny enormous gigantic enormous", 7) == {
        "enormous": 2,
        "gigantic": 1,
    }
