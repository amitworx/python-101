from main import membership_timings


def test_set_lookup_is_much_faster_than_list():
    list_time, set_time = membership_timings(size=50_000, repeats=50)
    assert set_time * 10 < list_time
