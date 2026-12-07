"""Run the whole pipeline: start the database, load, transform, test, collect results.

uv run python scripts/pipeline.py                # generate data and run everything
uv run python scripts/pipeline.py --source DIR   # load the CSV files of DIR instead
uv run python scripts/pipeline.py --defect D03   # plant one data defect (docs/defect-catalogue.md)
uv run python scripts/pipeline.py down           # remove the database
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

from data_quality_testing.database import conninfo
from data_quality_testing.defects import DATA_DEFECTS, plant
from data_quality_testing.generate import generate
from data_quality_testing.load import load_directory

ROOT = Path(__file__).resolve().parents[1]
ALLURE_RESULTS = ROOT / "reports" / "allure-results"


def run(*command: str) -> int:
    return subprocess.run(command, cwd=ROOT, check=False).returncode


def main(arguments: list[str]) -> int:
    if arguments == ["down"]:
        return run("docker", "compose", "down", "--volumes")
    options = dict([arguments]) if len(arguments) == 2 else {}
    defects = {defect.id: defect for defect in DATA_DEFECTS}
    known = set(options) <= {"--source", "--defect"}
    if arguments and not (options and known and options.get("--defect", "D01") in defects):
        print(__doc__)
        return 2

    if code := run("docker", "compose", "up", "--detach", "--wait"):
        return code
    if "--source" in options:
        source = Path(options["--source"]).resolve()
    elif "--defect" in options:
        # Its own directory and an empty database: earlier deliveries would mask the defect.
        source = ROOT / "data" / "defect"
        generate(source)
        plant(source, defects[options["--defect"]])
        run("docker", "compose", "down", "--volumes")
        if code := run("docker", "compose", "up", "--detach", "--wait"):
            return code
    else:
        source = ROOT / "data" / "generated"
        generate(source)
    for table, count in load_directory(conninfo(), source).items():
        print(f"raw.{table}: {count} rows added", flush=True)

    # Results of an earlier run must never be reported as the results of this one.
    shutil.rmtree(ROOT / "dbt" / "target", ignore_errors=True)
    shutil.rmtree(ALLURE_RESULTS, ignore_errors=True)
    os.environ["DBT_PROFILES_DIR"] = str(ROOT / "dbt")
    dbt = run("dbt", "build", "--project-dir", "dbt", "--log-path", "dbt/logs")
    os.environ["SOURCE_DIR"] = str(source)
    report = run(sys.executable, "-m", "pytest", "tests/quality", f"--alluredir={ALLURE_RESULTS}")
    return dbt or report


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
