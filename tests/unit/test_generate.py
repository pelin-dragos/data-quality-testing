from decimal import Decimal
from pathlib import Path

import pytest

from data_quality_testing.generate import generate
from data_quality_testing.load import read_rows
from data_quality_testing.tables import TABLES


@pytest.fixture
def data(tmp_path: Path) -> dict[str, list[list[str]]]:
    generate(tmp_path, orders=50, seed=7)
    return {
        table: read_rows(tmp_path / f"{table}.csv", columns) for table, columns in TABLES.items()
    }


def test_same_seed_gives_the_same_files(tmp_path: Path) -> None:
    generate(tmp_path / "a", orders=50, seed=7)
    generate(tmp_path / "b", orders=50, seed=7)
    generate(tmp_path / "c", orders=50, seed=8)
    files = [f"{table}.csv" for table in TABLES]
    assert all(
        (tmp_path / "a" / f).read_bytes() == (tmp_path / "b" / f).read_bytes() for f in files
    )
    assert any(
        (tmp_path / "a" / f).read_bytes() != (tmp_path / "c" / f).read_bytes() for f in files
    )


def test_references_and_keys_are_consistent(data: dict[str, list[list[str]]]) -> None:
    customers = {row[0] for row in data["customers"]}
    products = {row[0] for row in data["products"]}
    orders = {row[0] for row in data["orders"]}
    assert len(orders) == len(data["orders"]) == 50
    assert {row[1] for row in data["orders"]} <= customers
    assert {row[0] for row in data["order_lines"]} == orders
    assert {row[2] for row in data["order_lines"]} <= products
    keys = [(row[0], row[1]) for row in data["order_lines"]]
    assert len(keys) == len(set(keys))


def test_order_total_is_the_sum_of_its_lines(data: dict[str, list[list[str]]]) -> None:
    sums: dict[str, Decimal] = {}
    for order_id, _, _, quantity, price in data["order_lines"]:
        sums[order_id] = sums.get(order_id, Decimal(0)) + int(quantity) * Decimal(price)
    assert {row[0]: Decimal(row[4]) for row in data["orders"]} == sums
