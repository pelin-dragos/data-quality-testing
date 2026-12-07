import json
from pathlib import Path
from typing import Any

import pytest

from data_quality_testing.dbt_results import read_test_results


def write(tmp_path: Path, results: list[dict[str, Any]]) -> Path:
    path = tmp_path / "run_results.json"
    path.write_text(json.dumps({"results": results}), encoding="utf-8")
    return path


def test_only_data_tests_are_returned(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        [
            {"unique_id": "model.p.stg", "status": "success"},
            {"unique_id": "test.p.unique_id.abc", "status": "fail", "failures": 2},
        ],
    )
    [result] = read_test_results(path)
    assert (result.status, result.failures, result.message) == ("fail", 2, "")


def test_no_data_tests_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="no data test results"):
        read_test_results(write(tmp_path, [{"unique_id": "model.p.stg", "status": "success"}]))
