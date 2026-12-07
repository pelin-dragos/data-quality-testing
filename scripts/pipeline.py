"""Run the whole pipeline: start the database, load, transform, test, collect results.

uv run python scripts/pipeline.py          # run everything
uv run python scripts/pipeline.py down     # remove the database
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

from data_quality_testing.database import conninfo
from data_quality_testing.load import CUSTOMER_COLUMNS, load_table

ROOT = Path(__file__).resolve().parents[1]
ALLURE_RESULTS = ROOT / "reports" / "allure-results"


def run(*command: str) -> int:
    return subprocess.run(command, cwd=ROOT, check=False).returncode


def main(arguments: list[str]) -> int:
    if arguments == ["down"]:
        return run("docker", "compose", "down", "--volumes")
    if arguments:
        print(__doc__)
        return 2

    if code := run("docker", "compose", "up", "--detach", "--wait"):
        return code
    count = load_table(conninfo(), "customers", ROOT / "data" / "customers.csv", CUSTOMER_COLUMNS)
    print(f"loaded {count} rows into raw.customers", flush=True)

    # Results of an earlier run must never be reported as the results of this one.
    shutil.rmtree(ROOT / "dbt" / "target", ignore_errors=True)
    shutil.rmtree(ALLURE_RESULTS, ignore_errors=True)
    os.environ["DBT_PROFILES_DIR"] = str(ROOT / "dbt")
    dbt = run("dbt", "build", "--project-dir", "dbt", "--log-path", "dbt/logs")
    report = run(
        sys.executable, "-m", "pytest", "tests/dbt_results", f"--alluredir={ALLURE_RESULTS}"
    )
    return dbt or report


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
