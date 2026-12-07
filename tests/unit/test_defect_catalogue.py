from pathlib import Path

import pytest

from data_quality_testing.defects import CODE_DEFECTS, DATA_DEFECTS, DataDefect, plant
from data_quality_testing.generate import generate
from data_quality_testing.tables import TABLES

ROOT = Path(__file__).parents[2]


def contents(directory: Path) -> list[bytes]:
    return [(directory / f"{table}.csv").read_bytes() for table in TABLES]


@pytest.mark.parametrize("defect", DATA_DEFECTS, ids=lambda d: d.id)
def test_each_data_defect_changes_the_delivery(tmp_path: Path, defect: DataDefect) -> None:
    generate(tmp_path, orders=500)
    before = contents(tmp_path)
    plant(tmp_path, defect)
    assert contents(tmp_path) != before


def test_each_code_defect_still_applies_to_its_model() -> None:
    for defect in CODE_DEFECTS:
        text = (ROOT / "dbt" / "models" / defect.model).read_text(encoding="utf-8")
        assert text.count(defect.old) == 1, defect.id


def test_catalogue_document_matches_the_code() -> None:
    text = (ROOT / "docs" / "defect-catalogue.md").read_text(encoding="utf-8")
    lines = text.split("## Why some defects")[0].splitlines()
    documented = {}
    for line in lines:
        if line.startswith(("| D", "| C")) and line[3].isdigit():
            identifier, description, caught_by = [c.strip() for c in line.strip("|").split("|")]
            documented[identifier] = (description, caught_by)
    expected = {
        d.id: (d.description, ", ".join(sorted(d.expected)) or "**not detected**")
        for d in (*DATA_DEFECTS, *CODE_DEFECTS)
    }
    assert documented == expected
