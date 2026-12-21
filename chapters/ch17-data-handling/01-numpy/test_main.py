import numpy as np
from main import linear_algebra, random_numbers, speed


def test_vectorised_matches_python():
    python_time, numpy_time = speed(200_000)
    assert numpy_time < python_time


def test_matrix_product():
    assert linear_algebra().tolist() == [5_150_000, 3_150_000, 6_690_000]


def test_seeded_random_is_repeatable():
    assert np.array_equal(random_numbers(1), random_numbers(1))
    assert not np.array_equal(random_numbers(1), random_numbers(2))


def test_broadcasting_and_axis():
    a = np.array([[1, 2], [3, 4]])
    assert a.sum(axis=0).tolist() == [4, 6] and a.sum(axis=1).tolist() == [3, 7]
    assert (a - a.mean(axis=0)).tolist() == [[-1, -1], [1, 1]]
