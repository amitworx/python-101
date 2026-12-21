from main import Coordinate, build_conversation, to_degrees_text


def test_namedtuple():
    c = Coordinate(1.0, 2.0)
    assert c == (1.0, 2.0, "") and c.lon == 2.0
    assert c._replace(label="x").label == "x"


def test_degrees_text():
    assert (
        to_degrees_text(Coordinate(-33.8688, 151.2093))
        == "point: 33.8688°S, 151.2093°E"
    )


def test_typeddict_is_a_plain_dict():
    msgs = build_conversation("sys", "q")
    assert msgs == [
        {"role": "system", "content": "sys"},
        {"role": "user", "content": "q"},
    ]
    assert type(msgs[0]) is dict
