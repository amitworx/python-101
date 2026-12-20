from main import skills_report, unique_in_order


def test_unique_in_order():
    assert unique_in_order(["b", "a", "b", "c", "a"]) == ["b", "a", "c"]


def test_skills_report():
    report = skills_report({"py", "sql"}, {"py", "js"})
    assert report == {
        "matching": {"py"},
        "missing": {"sql"},
        "extra": {"js"},
        "all": {"py", "sql", "js"},
    }


def test_empty_braces_are_a_dict():
    assert type({}) is dict
    assert type(set()) is set
