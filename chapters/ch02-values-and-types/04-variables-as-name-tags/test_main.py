from main import add_student


def test_aliases_share_one_list():
    a = [1, 2]
    b = a
    b.append(3)
    assert a == [1, 2, 3]
    assert a is b


def test_copy_is_independent():
    a = [1, 2]
    b = a.copy()
    b.append(3)
    assert a == [1, 2]


def test_add_student_does_not_change_original():
    roster = ["Asha"]
    assert add_student(roster, "Ravi") == ["Asha", "Ravi"]
    assert roster == ["Asha"]


def test_rebinding_an_int_leaves_other_names_alone():
    a = 10
    b = a
    a += 1
    assert (a, b) == (11, 10)
