from main import add_task, chunk, top_n


def test_add_task_skips_duplicates():
    tasks = ["a"]
    assert add_task(tasks, "b") is None
    add_task(tasks, "b")
    assert tasks == ["a", "b"]


def test_top_n_leaves_original_alone():
    scores = [55, 91, 78, 99, 62]
    assert top_n(scores, 3) == [99, 91, 78]
    assert scores == [55, 91, 78, 99, 62]


def test_chunk():
    assert chunk(["a", "b", "c", "d", "e"], 2) == [["a", "b"], ["c", "d"], ["e"]]
    assert chunk([], 3) == []


def test_slicing_rules():
    xs = [0, 1, 2, 3, 4, 5]
    assert xs[1:4] == [1, 2, 3]
    assert xs[::-1] == [5, 4, 3, 2, 1, 0]
    assert xs[-2:] == [4, 5]


def test_list_of_lists_trap():
    shared = [[0] * 2] * 2  # two references to ONE inner list
    shared[0][0] = 9
    assert shared == [[9, 0], [9, 0]]
    separate = [[0] * 2 for _ in range(2)]
    separate[0][0] = 9
    assert separate == [[9, 0], [0, 0]]
