"""Defects planted on purpose, each with the rules that are expected to react to it.

Data defects change the delivered files. Code defects change a copy of a transformation. An empty
`expected` set means the suite does not detect the defect; those are listed, not hidden.
"""

import csv
from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from data_quality_testing.generate import write
from data_quality_testing.tables import TABLES

Rows = dict[str, list[list[str]]]


@dataclass(frozen=True)
class DataDefect:
    id: str
    description: str
    expected: frozenset[str]
    apply: Callable[[Rows], None]


@dataclass(frozen=True)
class CodeDefect:
    id: str
    description: str
    expected: frozenset[str]
    model: str
    old: str
    new: str


def money(value: Decimal) -> str:
    return f"{value:.2f}"


def duplicate_customer(rows: Rows) -> None:
    rows["customers"].append(list(rows["customers"][0]))


def duplicate_order_line(rows: Rows) -> None:
    rows["order_lines"].append(list(rows["order_lines"][0]))


def total_off_by_a_cent(rows: Rows) -> None:
    order = rows["orders"][0]
    order[4] = money(Decimal(order[4]) + Decimal("0.01"))


def order_loses_all_lines(rows: Rows) -> None:
    order_id = rows["orders"][0][0]
    rows["order_lines"] = [line for line in rows["order_lines"] if line[0] != order_id]


def order_loses_one_line(rows: Rows) -> None:
    for index, line in enumerate(rows["order_lines"]):
        if line[1] == "2":
            del rows["order_lines"][index]
            return
    raise ValueError("no order with two lines")


def order_before_signup(rows: Rows) -> None:
    rows["orders"][0][2] = "2025-01-01"


def shared_email(rows: Rows) -> None:
    rows["customers"][1][2] = rows["customers"][0][2]


def line_price_not_list_price(rows: Rows) -> None:
    line = rows["order_lines"][0]
    line[4] = money(Decimal(line[4]) + 1)
    order = next(order for order in rows["orders"] if order[0] == line[0])
    order[4] = money(Decimal(order[4]) + int(line[3]))


def unknown_customer(rows: Rows) -> None:
    rows["orders"][0][1] = "C999999"


def unknown_status(rows: Rows) -> None:
    rows["orders"][0][3] = "lost"


def decimal_comma_in_prices(rows: Rows) -> None:
    for line in rows["order_lines"][::20]:
        line[4] = line[4].replace(".", ",")


def wrong_quantity_with_matching_total(rows: Rows) -> None:
    line = rows["order_lines"][0]
    line[3] = str(int(line[3]) + 1)
    order = next(order for order in rows["orders"] if order[0] == line[0])
    order[4] = money(Decimal(order[4]) + Decimal(line[4]))


def last_orders_never_delivered(rows: Rows) -> None:
    lost = {order[0] for order in rows["orders"][-25:]}
    rows["orders"] = rows["orders"][:-25]
    rows["order_lines"] = [line for line in rows["order_lines"] if line[0] not in lost]


def wrong_but_valid_country(rows: Rows) -> None:
    customer = rows["customers"][0]
    customer[3] = "DE" if customer[3] != "DE" else "FR"


def order_in_the_future(rows: Rows) -> None:
    rows["orders"][0][2] = "2099-01-01"


def rules(*names: str) -> frozenset[str]:
    return frozenset(names)


DATA_DEFECTS = (
    DataDefect("D01", "A customer is delivered twice", rules("DQ-08"), duplicate_customer),
    DataDefect("D02", "An order line is delivered twice", rules("DQ-08"), duplicate_order_line),
    DataDefect("D03", "An order total is off by 0.01", rules("DQ-05"), total_off_by_a_cent),
    DataDefect("D04", "An order arrives without lines", rules("DQ-06"), order_loses_all_lines),
    DataDefect("D05", "One line of an order is lost", rules("DQ-05"), order_loses_one_line),
    DataDefect("D06", "An order predates the signup", rules("DQ-07"), order_before_signup),
    DataDefect("D07", "Two customers share an e-mail", rules("DQ-11"), shared_email),
    DataDefect("D08", "A line is not at list price", rules("DQ-10"), line_price_not_list_price),
    DataDefect(
        "D09", "An order names an unknown customer", rules("DQ-08", "DQ-13"), unknown_customer
    ),
    DataDefect("D10", "An order has an unknown status", rules("DQ-08", "DQ-13"), unknown_status),
    DataDefect(
        "D11",
        "One price in twenty uses a decimal comma",
        rules("DQ-05", "DQ-06", "DQ-08", "DQ-09"),
        decimal_comma_in_prices,
    ),
    DataDefect(
        "D12",
        "A wrong quantity, with the total changed to match",
        rules(),
        wrong_quantity_with_matching_total,
    ),
    DataDefect(
        "D13", "The last 25 orders are never delivered", rules(), last_orders_never_delivered
    ),
    DataDefect("D14", "A wrong but valid country code", rules(), wrong_but_valid_country),
    DataDefect("D15", "An order is dated in the year 2099", rules("DQ-12"), order_in_the_future),
)

CODE_DEFECTS = (
    CodeDefect(
        "C01",
        "Daily sales include cancelled orders",
        rules("REC-05"),
        "marts/daily_sales.sql",
        "where o.status <> 'cancelled'",
        "",
    ),
    CodeDefect(
        "C02",
        "The line amount ignores the quantity",
        rules("DQ-05", "REC-04"),
        "marts/fct_order_lines.sql",
        "(l.quantity * l.unit_price)",
        "l.unit_price",
    ),
    CodeDefect(
        "C03",
        "Order facts drop cancelled orders",
        rules("REC-04", "relationships_fct_order_lines"),
        "marts/fct_orders.sql",
        "on c.customer_id = o.customer_id",
        "on c.customer_id = o.customer_id\nwhere o.status <> 'cancelled'",
    ),
    CodeDefect(
        "C04",
        "A customer country is dropped from the dimension",
        rules("REC-03", "REC-04", "relationships_fct_order_lines"),
        "marts/dim_customers.sql",
        "from {{ ref('stg_customers') }}",
        "from {{ ref('stg_customers') }}\nwhere country <> 'RO'",
    ),
    CodeDefect(
        "C05",
        "Staging reports shipped orders as delivered",
        rules(),
        "staging/int_orders_checked.sql",
        "lower(trim(r.status)) as status",
        "replace(lower(trim(r.status)), 'shipped', 'delivered') as status",
    ),
    CodeDefect(
        "C06",
        "Staging stops lower-casing e-mail addresses",
        rules(),
        "staging/int_customers_checked.sql",
        "lower(trim(email)) as email",
        "trim(email) as email",
    ),
)


def plant(directory: Path, defect: DataDefect) -> None:
    """Rewrite the files of `directory` with the defect in them."""
    rows: Rows = {}
    for table in TABLES:
        with (directory / f"{table}.csv").open(newline="", encoding="utf-8") as handle:
            rows[table] = list(csv.reader(handle))[1:]
    defect.apply(rows)
    for table, columns in TABLES.items():
        write(directory / f"{table}.csv", columns, map(tuple, rows[table]))
