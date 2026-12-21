from evals import CASES, Case, keyword_baseline, run_eval


def test_report_counts_and_lists_failures() -> None:
    cases = [Case("good", "positive"), Case("bad", "negative"), Case("meh", "mixed")]
    report = run_eval(lambda review: "positive", cases)
    assert (report.total, report.correct) == (3, 1)
    assert [c.review for c, _ in report.failures] == ["bad", "meh"]
    assert "1/3 correct (33%)" in str(report)


def test_errors_count_as_wrong_answers() -> None:
    def broken(review: str) -> str:
        raise TimeoutError

    report = run_eval(broken, CASES[:2])
    assert report.correct == 0 and report.failures[0][1] == "error: TimeoutError"


def test_keyword_baseline_score_is_known() -> None:
    report = run_eval(keyword_baseline, CASES)
    assert report.correct == 6  # the double negative and the hedged praise fool it
    assert {c.review for c, _ in report.failures} == {
        "I wouldn't say it's terrible.",
        "Not bad at all, honestly better than my last one.",
    }
