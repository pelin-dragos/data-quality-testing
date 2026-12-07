"""Load source files into the raw schema, unchanged: every column is text, nothing is rejected."""

import csv
from pathlib import Path

import psycopg
from psycopg import sql

CUSTOMER_COLUMNS = ("customer_id", "full_name", "email", "country", "created_at")


class SourceSchemaError(ValueError):
    """The source file does not have the expected columns."""


def read_rows(path: Path, columns: tuple[str, ...]) -> list[list[str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        header = tuple(next(reader, []))
        if header != columns:
            raise SourceSchemaError(f"{path.name}: expected columns {columns}, found {header}")
        rows = list(reader)
    for number, row in enumerate(rows, start=2):
        if len(row) != len(columns):
            raise SourceSchemaError(f"{path.name}: record {number} has {len(row)} fields")
    return rows


def load_table(conninfo: str, table: str, path: Path, columns: tuple[str, ...]) -> int:
    """Replace the content of raw.<table> with the file, in one transaction. Returns row count."""
    rows = read_rows(path, columns)
    name = sql.Identifier("raw", table)
    fields = sql.SQL(", ").join(map(sql.Identifier, columns))
    definitions = sql.SQL(", ").join(
        sql.SQL("{} text").format(sql.Identifier(column)) for column in columns
    )
    with psycopg.connect(conninfo) as connection, connection.cursor() as cursor:
        cursor.execute("create schema if not exists raw")
        cursor.execute(sql.SQL("create table if not exists {} ({})").format(name, definitions))
        # Truncate instead of drop: staging views depend on the table.
        cursor.execute(sql.SQL("truncate {}").format(name))
        with cursor.copy(sql.SQL("copy {} ({}) from stdin").format(name, fields)) as copy:
            for row in rows:
                copy.write_row(row)
    return len(rows)
