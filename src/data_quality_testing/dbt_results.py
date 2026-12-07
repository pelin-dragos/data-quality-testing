"""Read dbt's run_results.json so that each dbt data test can be reported as its own case."""

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DbtTestResult:
    unique_id: str
    status: str
    failures: int | None
    message: str
    compiled_sql: str


def read_test_results(path: Path) -> list[DbtTestResult]:
    """Return the data test results. Missing or empty results are an error, never a silent pass."""
    document = json.loads(path.read_text(encoding="utf-8"))
    results = [
        DbtTestResult(
            unique_id=entry["unique_id"],
            status=entry["status"],
            failures=entry.get("failures"),
            message=entry.get("message") or "",
            compiled_sql=entry.get("compiled_code") or "",
        )
        for entry in document["results"]
        if entry["unique_id"].startswith("test.")
    ]
    if not results:
        raise ValueError(f"{path} contains no data test results")
    return results
