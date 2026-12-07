"""Load source files into the raw schema, unchanged: every column is text, nothing is rejected.

Each delivered file is one load batch, identified by its content. Delivering the same file again
changes nothing; a file with new content is appended next to the earlier ones.
"""

import csv
import hashlib
from pathlib import Path

import psycopg
from psycopg import sql

from data_quality_testing.tables import TABLES


class SourceSchemaError(ValueError):
    """The source file does not have the expected columns."""


def describe_header_change(expected: tuple[str, ...], found: tuple[str, ...]) -> str:
    missing = [column for column in expected if column not in found]
    unexpected = [column for column in found if column not in expected]
    changes = []
    if missing:
        changes.append(f"missing columns {missing}")
    if unexpected:
        changes.append(f"unexpected columns {unexpected}")
    if not changes:
        changes.append("columns reordered or repeated")
    return f"{', '.join(changes)} (expected {list(expected)}, found {list(found)})"


def read_rows(path: Path, columns: tuple[str, ...]) -> list[list[str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        header = tuple(next(reader, []))
        if header != columns:
            raise SourceSchemaError(f"{path.name}: {describe_header_change(columns, header)}")
        rows = list(reader)
    for number, row in enumerate(rows, start=2):
        if len(row) != len(columns):
            raise SourceSchemaError(f"{path.name}: record {number} has {len(row)} fields")
    return rows


def create_raw_tables(cursor: psycopg.Cursor) -> None:
    cursor.execute("create schema if not exists raw")
    cursor.execute(
        """
        create table if not exists raw.load_batches (
            batch_id bigint generated always as identity primary key,
            table_name text not null,
            file_sha256 text not null,
            row_count integer not null,
            loaded_at timestamptz not null default now(),
            unique (table_name, file_sha256)
        )
        """
    )
    for table, columns in TABLES.items():
        definitions = sql.SQL(", ").join(
            sql.SQL("{} text").format(sql.Identifier(column)) for column in columns
        )
        cursor.execute(
            sql.SQL(
                "create table if not exists {} ("
                "_batch_id bigint not null references raw.load_batches, "
                "_row_number integer not null, {})"
            ).format(sql.Identifier("raw", table), definitions)
        )


def load_file(cursor: psycopg.Cursor, table: str, path: Path) -> int:
    """Append one file as a new batch. Returns the rows added, 0 for a file already loaded."""
    columns = TABLES[table]
    rows = read_rows(path, columns)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    cursor.execute(
        "insert into raw.load_batches (table_name, file_sha256, row_count) values (%s, %s, %s) "
        "on conflict (table_name, file_sha256) do nothing returning batch_id",
        (table, digest, len(rows)),
    )
    batch = cursor.fetchone()
    if batch is None:
        return 0
    fields = sql.SQL(", ").join(map(sql.Identifier, ("_batch_id", "_row_number", *columns)))
    statement = sql.SQL("copy {} ({}) from stdin").format(sql.Identifier("raw", table), fields)
    with cursor.copy(statement) as copy:
        for number, row in enumerate(rows, start=1):
            copy.write_row((batch[0], number, *row))
    return len(rows)


def load_directory(conninfo: str, directory: Path) -> dict[str, int]:
    """Load every table's file in one transaction: a bad file means nothing is loaded."""
    with psycopg.connect(conninfo) as connection, connection.cursor() as cursor:
        create_raw_tables(cursor)
        return {table: load_file(cursor, table, directory / f"{table}.csv") for table in TABLES}
