"""Transformation regression: a small fixed delivery must give exactly the expected tables."""

import csv
from collections.abc import Callable

import pytest
from conftest import ROOT, Warehouse

GOLDEN = ROOT / "tests" / "fixtures" / "golden"
EXPECTED = sorted(path.stem for path in (GOLDEN / "expected").glob("*.csv"))


@pytest.fixture(scope="module")
def built(warehouse: Callable[[], Warehouse]) -> Warehouse:
    db = warehouse()
    db.load(GOLDEN)
    result = db.dbt("build")
    assert result.returncode == 0, result.stdout
    return db


def test_every_mart_has_an_expected_result() -> None:
    marts = sorted(path.stem for path in (ROOT / "dbt" / "models" / "marts").glob("*.sql"))
    assert marts == EXPECTED


def actual_and_expected(db: Warehouse, table: str) -> tuple[list[list[str]], list[list[str]]]:
    with (GOLDEN / "expected" / f"{table}.csv").open(newline="", encoding="utf-8") as handle:
        header, *expected = list(csv.reader(handle))
    columns = ", ".join(header)
    actual = db.query(f"select {columns} from marts.{table} order by {columns}")
    return [[str(value) for value in row] for row in actual], sorted(expected)


@pytest.mark.parametrize("table", EXPECTED)
def test_mart_matches_expected(built: Warehouse, table: str) -> None:
    actual, expected = actual_and_expected(built, table)
    assert actual == expected
