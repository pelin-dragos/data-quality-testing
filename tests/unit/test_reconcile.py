from data_quality_testing.reconcile import differences


def test_identical_rows_have_no_differences() -> None:
    assert differences([["a", "1"]], [["a", "1"]]) == []


def test_lost_row_and_changed_value_are_both_reported() -> None:
    problems = differences([["a"], ["b"]], [["x"]])
    assert problems == ["file has 2 rows, raw has 1", "row 1: file ['a'], raw ['x']"]
