"""Compare a delivered file with what the raw schema holds for it, row by row and value by value.

Counts and totals can match while the rows are wrong, so the rows themselves are compared.
"""

import hashlib
from pathlib import Path

import psycopg
from psycopg import sql

from data_quality_testing.load import read_rows
from data_quality_testing.tables import TABLES


def differences(file_rows: list[list[str]], raw_rows: list[list[str]]) -> list[str]:
    """Describe how the two differ; an empty list means they are identical."""
    problems = []
    if len(file_rows) != len(raw_rows):
        problems.append(f"file has {len(file_rows)} rows, raw has {len(raw_rows)}")
    for number, (expected, found) in enumerate(zip(file_rows, raw_rows, strict=False), start=1):
        if expected != found:
            problems.append(f"row {number}: file {expected}, raw {found}")
    return problems[:20]


def reconcile_file(cursor: psycopg.Cursor, table: str, path: Path) -> list[str]:
    columns = TABLES[table]
    cursor.execute(
        "select batch_id from raw.load_batches where table_name = %s and file_sha256 = %s",
        (table, hashlib.sha256(path.read_bytes()).hexdigest()),
    )
    batch = cursor.fetchone()
    if batch is None:
        return [f"{path.name} was never loaded"]
    cursor.execute(
        sql.SQL("select {} from {} where _batch_id = %s order by _row_number").format(
            sql.SQL(", ").join(map(sql.Identifier, columns)), sql.Identifier("raw", table)
        ),
        (batch[0],),
    )
    return differences(read_rows(path, columns), [list(row) for row in cursor.fetchall()])
