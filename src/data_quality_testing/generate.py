"""Write clean, synthetic shop data. The same seed and size always give the same bytes."""

import csv
import random
from collections.abc import Iterable
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from data_quality_testing.tables import TABLES

COUNTRIES = ("RO", "DE", "FR", "IT", "ES", "NL")
CATEGORIES = ("hand tools", "power tools", "fasteners", "paint", "safety")
STATUSES = ("placed", "shipped", "delivered", "cancelled")
FIRST_DAY = date(2026, 1, 1)
PRODUCTS = 200


def write(path: Path, columns: tuple[str, ...], rows: Iterable[tuple[object, ...]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)


def generate(directory: Path, orders: int = 10_000, seed: int = 1) -> None:
    rng = random.Random(seed)
    directory.mkdir(parents=True, exist_ok=True)

    customers = []
    signed_up: dict[str, date] = {}
    for number in range(1, max(orders // 5, 1) + 1):
        customer_id = f"C{number:06d}"
        signed_up[customer_id] = FIRST_DAY + timedelta(days=rng.randrange(180))
        customers.append(
            (
                customer_id,
                f"Customer {number}",
                f"customer{number}@example.com",
                rng.choice(COUNTRIES),
                signed_up[customer_id].isoformat(),
            )
        )

    prices = {f"P{n:04d}": Decimal(rng.randrange(50, 50_000)) / 100 for n in range(1, PRODUCTS + 1)}
    products = [
        (product_id, f"Product {product_id}", rng.choice(CATEGORIES), f"{price:.2f}")
        for product_id, price in prices.items()
    ]

    customer_ids = list(signed_up)
    product_ids = list(prices)
    order_rows = []
    line_rows = []
    for number in range(1, orders + 1):
        order_id = f"O{number:08d}"
        customer_id = rng.choice(customer_ids)
        total = Decimal(0)
        for line_number, product_id in enumerate(rng.sample(product_ids, rng.randint(1, 5)), 1):
            quantity = rng.randint(1, 4)
            total += quantity * prices[product_id]
            line_rows.append(
                (order_id, line_number, product_id, quantity, f"{prices[product_id]:.2f}")
            )
        ordered_on = signed_up[customer_id] + timedelta(days=rng.randrange(150))
        order_rows.append(
            (order_id, customer_id, ordered_on.isoformat(), rng.choice(STATUSES), f"{total:.2f}")
        )

    for table, rows in (
        ("customers", customers),
        ("products", products),
        ("orders", order_rows),
        ("order_lines", line_rows),
    ):
        write(directory / f"{table}.csv", TABLES[table], rows)
