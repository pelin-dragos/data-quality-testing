"""One pytest case per dbt data test of the last `dbt build`, so they appear in Allure."""

import warnings
from pathlib import Path

import allure
import pytest

from data_quality_testing.dbt_results import DbtTestResult, read_test_results

RUN_RESULTS = Path(__file__).parents[2] / "dbt" / "target" / "run_results.json"


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    results = read_test_results(RUN_RESULTS)
    metafunc.parametrize("result", results, ids=[r.unique_id.split(".")[2] for r in results])


def test_dbt_data_test(result: DbtTestResult) -> None:
    allure.attach(result.compiled_sql, "compiled SQL", allure.attachment_type.TEXT)
    if result.status == "warn":
        # pytest has no "warning" outcome; the tag makes the case findable in the report.
        allure.dynamic.tag("dbt-warn")  # type: ignore[no-untyped-call]
        warnings.warn(f"{result.unique_id}: {result.message}", stacklevel=1)
        return
    # "skipped" and "error" fail too: a rule that did not run has not passed.
    assert result.status == "pass", f"{result.status}: {result.message}"
