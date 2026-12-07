"""The transformations against hand-written bad rows."""

from collections.abc import Callable
from pathlib import Path

import pytest
from conftest import ROOT, Warehouse

from data_quality_testing.load import SourceSchemaError
from data_quality_testing.tables import TABLES

FIXTURES = ROOT / "tests" / "fixtures"


@pytest.fixture(scope="module")
def first_load(warehouse: Callable[[], Warehouse]) -> Warehouse:
    db = warehouse()
    db.load(FIXTURES / "first")
    # `run`, not `build`: these rows are bad on purpose and would stop on the quality rules.
    assert db.dbt("run").returncode == 0
    return db


def test_each_bad_row_is_rejected_with_its_reason(first_load: Warehouse) -> None:
    rejected = first_load.query(
        "select table_name, row_number, reason from staging.rejects order by 1, 2"
    )
    assert rejected == [
        ("customers", 2, "invalid created_at"),
        ("customers", 3, "invalid email"),
        ("customers", 4, "duplicate key in file"),
        ("order_lines", 2, "unknown product"),
        ("order_lines", 3, "invalid quantity"),
        ("order_lines", 4, "unknown order"),
        ("orders", 2, "unknown customer"),
        ("orders", 3, "invalid order_date"),
        ("products", 2, "invalid unit_price"),
        ("products", 3, "invalid unit_price"),
    ]


def test_accepted_values_are_cleaned(first_load: Warehouse) -> None:
    assert first_load.query(
        "select email, country from marts.dim_customers where customer_id = 'C1'"
    ) == [("ada@example.com", "RO")]
    assert first_load.query(
        "select full_name from marts.dim_customers where customer_id = 'C4'"
    ) == [("Dan New",)]


@pytest.mark.parametrize("table", TABLES)
def test_no_raw_row_is_unaccounted_for(first_load: Warehouse, table: str) -> None:
    [(raw,)] = first_load.query(f"select count(*) from raw.{table}")
    statuses = dict(
        first_load.query(f"select row_status, count(*) from staging.int_{table}_checked group by 1")
    )
    assert sum(statuses.values()) == raw
    assert first_load.query(f"select count(*) from staging.stg_{table}") == [
        (statuses.get("accepted", 0),)
    ]


def test_same_files_again_add_nothing(first_load: Warehouse) -> None:
    before = first_load.query("select count(*), sum(row_count) from raw.load_batches")
    assert set(first_load.load(FIXTURES / "first").values()) == {0}
    assert first_load.query("select count(*), sum(row_count) from raw.load_batches") == before


def test_bad_header_loads_nothing(first_load: Warehouse, tmp_path: Path) -> None:
    for table in TABLES:
        content = (FIXTURES / "second" / f"{table}.csv").read_text(encoding="utf-8")
        (tmp_path / f"{table}.csv").write_text(content, encoding="utf-8")
    # The last file loaded is the broken one: the earlier, new customers file must be rolled back.
    (tmp_path / "order_lines.csv").write_text("order_id,qty\nO1,1\n", encoding="utf-8")
    before = first_load.query("select count(*) from raw.load_batches")
    with pytest.raises(SourceSchemaError):
        first_load.load(tmp_path)
    assert first_load.query("select count(*) from raw.load_batches") == before


# Runs last in this file: it changes the shared database.
def test_newer_file_updates_and_a_broken_row_keeps_the_old_version(first_load: Warehouse) -> None:
    added = first_load.load(FIXTURES / "second")
    assert added == {"customers": 2, "products": 0, "orders": 0, "order_lines": 0}
    assert first_load.dbt("run").returncode == 0
    assert first_load.query(
        "select customer_id, full_name from marts.dim_customers order by customer_id"
    ) == [
        ("C1", "Ada Renamed"),
        ("C4", "Dan New"),
    ]
    assert first_load.query(
        "select count(*) from staging.int_customers_checked where row_status = 'superseded'"
    ) == [(1,)]
