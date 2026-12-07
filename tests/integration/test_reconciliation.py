"""Each reconciliation check must pass on good data and fail when the data is damaged."""

from collections.abc import Callable

import psycopg
import pytest
from conftest import ROOT, Warehouse

from data_quality_testing.database import conninfo
from data_quality_testing.reconcile import reconcile_file

GOLDEN = ROOT / "tests" / "fixtures" / "golden"

# One kind of damage per check. Several leave counts or totals unchanged.
DAMAGE = {
    "rec_02_raw_rows_accounted_for": "delete from staging.int_orders_checked where order_id = 'O1'",
    "rec_03_customers_and_products": (
        "update marts.dim_customers set country = 'FR' where customer_id = 'C1'"
    ),
    "rec_04_orders_and_lines": (
        "update marts.fct_orders set total_amount = case order_id when 'O1' then 99.90 "
        "else 21.30 end where order_id in ('O1', 'O2')"
    ),
    "rec_05_daily_sales": "update marts.daily_sales set units = units + 1",
}


@pytest.fixture
def loaded(warehouse: Callable[[], Warehouse]) -> Warehouse:
    db = warehouse()
    db.load(GOLDEN)
    return db


@pytest.fixture
def built(loaded: Warehouse) -> Warehouse:
    assert loaded.dbt("run").returncode == 0
    return loaded


def execute(db: Warehouse, statement: str) -> None:
    with psycopg.connect(conninfo(db.name)) as connection:
        connection.execute(statement)


@pytest.mark.parametrize("check", DAMAGE)
def test_check_detects_damage(built: Warehouse, check: str) -> None:
    clean = built.dbt("test", "--select", check)
    assert clean.returncode == 0, clean.stdout
    execute(built, DAMAGE[check])
    damaged = built.dbt("test", "--select", check)
    assert damaged.returncode == 1, damaged.stdout
    assert "FAIL" in damaged.stdout


def test_file_reconciliation_detects_a_changed_value(loaded: Warehouse) -> None:
    with psycopg.connect(conninfo(loaded.name)) as connection, connection.cursor() as cursor:
        assert reconcile_file(cursor, "orders", GOLDEN / "orders.csv") == []
        cursor.execute("update raw.orders set total_amount = '21.3' where order_id = 'O1'")
        [problem] = reconcile_file(cursor, "orders", GOLDEN / "orders.csv")
        assert problem.startswith("row 1:")
        connection.rollback()


def test_file_that_was_not_loaded_is_reported(loaded: Warehouse) -> None:
    other = ROOT / "tests" / "fixtures" / "first" / "orders.csv"
    with psycopg.connect(conninfo(loaded.name)) as connection, connection.cursor() as cursor:
        assert reconcile_file(cursor, "orders", other) == ["orders.csv was never loaded"]
