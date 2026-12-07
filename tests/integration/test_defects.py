"""Both directions: clean data raises nothing, and each planted defect raises exactly its rules."""

import json
import re
import shutil
from collections.abc import Callable
from pathlib import Path

import pytest
from conftest import ROOT, Warehouse
from test_golden import EXPECTED, GOLDEN, actual_and_expected

from data_quality_testing.defects import (
    CODE_DEFECTS,
    DATA_DEFECTS,
    CodeDefect,
    DataDefect,
    plant,
)
from data_quality_testing.generate import generate

pytestmark = pytest.mark.defects

ORDERS = 500


def rule_name(unique_id: str) -> str:
    name = unique_id.split(".")[2]
    if match := re.match(r"(dq|rec)_(\d\d)_", name):
        return f"{match[1].upper()}-{match[2]}"
    return re.sub(r"(relationships_fct_order_lines)_.*", r"\1", name)


def fired_rules(db: Warehouse, project: str = "dbt") -> set[str]:
    """Run every model, then every test, and name the tests that did not pass."""
    run = db.dbt("run", project=project)
    assert run.returncode == 0, run.stdout
    db.dbt("test", project=project)
    results = json.loads((db.target / "run_results.json").read_text(encoding="utf-8"))["results"]
    assert len(results) > 20, "the tests did not run"
    assert not [r for r in results if r["status"] in ("error", "skipped")], results
    return {rule_name(r["unique_id"]) for r in results if r["status"] in ("fail", "warn")}


def test_clean_data_raises_nothing(warehouse: Callable[[], Warehouse], tmp_path: Path) -> None:
    generate(tmp_path, orders=ORDERS)
    db = warehouse()
    db.load(tmp_path)
    assert fired_rules(db) == set()


@pytest.mark.parametrize("defect", DATA_DEFECTS, ids=lambda d: d.id)
def test_data_defect(
    warehouse: Callable[[], Warehouse], tmp_path: Path, defect: DataDefect
) -> None:
    generate(tmp_path, orders=ORDERS)
    plant(tmp_path, defect)
    db = warehouse()
    db.load(tmp_path)
    assert fired_rules(db) == defect.expected


def mutated_project(directory: Path, defect: CodeDefect) -> str:
    """A copy of the dbt project with the defect in one model."""
    project = directory / "dbt"
    shutil.copytree(ROOT / "dbt", project, ignore=shutil.ignore_patterns("target", "logs"))
    model = project / "models" / defect.model
    text = model.read_text(encoding="utf-8")
    assert text.count(defect.old) == 1
    model.write_text(text.replace(defect.old, defect.new), encoding="utf-8")
    return str(project)


@pytest.mark.parametrize("defect", CODE_DEFECTS, ids=lambda d: d.id)
def test_code_defect(
    warehouse: Callable[[], Warehouse], tmp_path: Path, defect: CodeDefect
) -> None:
    project = mutated_project(tmp_path, defect)
    generate(tmp_path / "data", orders=ORDERS)
    db = warehouse()
    db.load(tmp_path / "data")
    assert fired_rules(db, project=project) == defect.expected


# What the rules miss in a transformation, the golden dataset has to catch.
@pytest.mark.parametrize("defect", [d for d in CODE_DEFECTS if not d.expected], ids=lambda d: d.id)
def test_golden_dataset_catches_what_rules_miss(
    warehouse: Callable[[], Warehouse], tmp_path: Path, defect: CodeDefect
) -> None:
    db = warehouse()
    db.load(GOLDEN)
    run = db.dbt("run", project=mutated_project(tmp_path, defect))
    assert run.returncode == 0, run.stdout
    results = [actual_and_expected(db, table) for table in EXPECTED]
    assert any(actual != expected for actual, expected in results)
