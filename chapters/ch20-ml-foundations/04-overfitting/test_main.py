from pathlib import Path

from main import errors_by_degree, plot_fits, ridge_rescue, tree_depths


def test_training_error_always_falls_with_flexibility() -> None:
    rows = errors_by_degree([1, 3, 6, 9])
    train = [r[1] for r in rows]
    assert train == sorted(train, reverse=True)


def test_test_error_is_u_shaped() -> None:
    (_, _, t1), (_, _, t3), (_, _, t6), (_, _, t9) = errors_by_degree([1, 3, 6, 9])
    assert t3 < t1  # degree 1 underfits
    assert t3 < t6 < t9  # high degrees overfit
    assert t9 > 10 * t3


def test_ridge_helps_the_overfitted_model() -> None:
    rows = ridge_rescue()
    tests = {alpha: test for alpha, _, test in rows}
    assert tests[0.1] < tests[0.0] / 10
    assert tests[10.0] > tests[0.1]  # too much regularisation underfits


def test_unlimited_tree_memorises_training_data() -> None:
    rows = {depth: (train, test) for depth, train, test in tree_depths()}
    assert rows[None][0] == 0.0
    assert rows[None][1] > rows[3][1]


def test_plot(tmp_path: Path) -> None:
    plot_fits(tmp_path / "fits.png")
    assert (tmp_path / "fits.png").read_bytes()[:4] == b"\x89PNG"
