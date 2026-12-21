import pytest
from main import FieldError, check, validate_signup


def test_valid_form_passes():
    validate_signup({"username": "amit", "email": "a@b.com", "age": "30"})


def test_all_errors_reported_together():
    with pytest.raises(ExceptionGroup) as info:
        validate_signup({"username": "a", "email": "x", "age": "5"})
    assert [e.field for e in info.value.exceptions] == ["username", "email", "age"]


def test_group_split():
    with pytest.raises(ExceptionGroup) as info:
        validate_signup({"username": "a", "email": "a@b.c", "age": "abc"})
    field_errors, rest = info.value.split(FieldError)
    assert len(field_errors.exceptions) == 1
    assert isinstance(rest.exceptions[0], TypeError)


def test_check_messages():
    assert check({"username": "amit", "email": "a@b", "age": "20"}) == ["all good"]
    assert check({"username": "am", "email": "a@b", "age": "x"}) == [
        "fix username: username: must be at least 3 characters",
        "type problem: age: 'x' is not a whole number",
    ]
