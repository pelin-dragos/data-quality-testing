"""Run the real pipeline against its own database, with hand-written bad rows.

Needs the database of compose.yaml:  docker compose up --detach --wait
"""

import os
import subprocess
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import psycopg
import pytest

from data_quality_testing.database import conninfo
from data_quality_testing.load import SourceSchemaError, load_directory

ROOT = Path(__file__).parents[2]
FIXTURES = ROOT / "tests" / "fixtures"
DATABASE = "shop_integration_test"
TABLES = ("customers", "products", "orders", "order_lines")


def query(statement: str) -> list[tuple[Any, ...]]:
    with psycopg.connect(conninfo(DATABASE)) as connection:
        return connection.execute(statement).fetchall()


def transform(target: Path) -> None:
    subprocess.run(
        ["dbt", "build", "--project-dir", "dbt", "--profiles-dir", "dbt",
         "--target-path", str(target), "--log-path", str(target / "logs")],
        cwd=ROOT,
        env={**os.environ, "DB_NAME": DATABASE},
        check=True,
    )  # fmt: skip


@pytest.fixture(scope="module")
def database() -> Iterator[None]:
    with psycopg.connect(conninfo("shop"), autocommit=True) as admin:
        admin.execute(f"drop database if exists {DATABASE} with (force)")
        admin.execute(f"create database {DATABASE}")
        yield
        admin.execute(f"drop database {DATABASE} with (force)")


@pytest.fixture(scope="module")
def first_load(database: None, tmp_path_factory: pytest.TempPathFactory) -> Path:
    load_directory(conninfo(DATABASE), FIXTURES / "first")
    target = tmp_path_factory.mktemp("dbt")
    transform(target)
    return target


def test_each_bad_row_is_rejected_with_its_reason(first_load: Path) -> None:
    rejected = query("select table_name, row_number, reason from staging.rejects order by 1, 2")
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


def test_accepted_values_are_cleaned(first_load: Path) -> None:
    assert query("select email, country from marts.dim_customers where customer_id = 'C1'") == [
        ("ada@example.com", "RO")
    ]
    assert query("select full_name from marts.dim_customers where customer_id = 'C4'") == [
        ("Dan New",)
    ]


@pytest.mark.parametrize("table", TABLES)
def test_no_raw_row_is_unaccounted_for(first_load: Path, table: str) -> None:
    [(raw,)] = query(f"select count(*) from raw.{table}")
    statuses = dict(
        query(f"select row_status, count(*) from staging.int_{table}_checked group by 1")
    )
    assert sum(statuses.values()) == raw
    assert query(f"select count(*) from staging.stg_{table}") == [(statuses.get("accepted", 0),)]


def test_same_files_again_add_nothing(first_load: Path) -> None:
    before = query("select count(*), sum(row_count) from raw.load_batches")
    assert set(load_directory(conninfo(DATABASE), FIXTURES / "first").values()) == {0}
    assert query("select count(*), sum(row_count) from raw.load_batches") == before


def test_bad_header_loads_nothing(first_load: Path, tmp_path: Path) -> None:
    for table in TABLES:
        content = (FIXTURES / "second" / f"{table}.csv").read_text(encoding="utf-8")
        (tmp_path / f"{table}.csv").write_text(content, encoding="utf-8")
    # The last file loaded is the broken one: the earlier, new customers file must be rolled back.
    (tmp_path / "order_lines.csv").write_text("order_id,qty\nO1,1\n", encoding="utf-8")
    before = query("select count(*) from raw.load_batches")
    with pytest.raises(SourceSchemaError):
        load_directory(conninfo(DATABASE), tmp_path)
    assert query("select count(*) from raw.load_batches") == before


# Runs last in this file: it changes the shared database.
def test_newer_file_updates_and_a_broken_row_keeps_the_old_version(first_load: Path) -> None:
    added = load_directory(conninfo(DATABASE), FIXTURES / "second")
    assert added == {"customers": 2, "products": 0, "orders": 0, "order_lines": 0}
    transform(first_load)
    assert query("select customer_id, full_name from marts.dim_customers order by customer_id") == [
        ("C1", "Ada Renamed"),
        ("C4", "Dan New"),
    ]
    assert query(
        "select count(*) from staging.int_customers_checked where row_status = 'superseded'"
    ) == [(1,)]
