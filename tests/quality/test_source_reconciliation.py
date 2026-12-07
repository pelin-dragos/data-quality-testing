"""REC-01: every delivered file is in the raw schema exactly as delivered."""

import os
from pathlib import Path

import psycopg
import pytest

from data_quality_testing.database import conninfo
from data_quality_testing.reconcile import reconcile_file
from data_quality_testing.tables import TABLES


@pytest.mark.parametrize("table", TABLES)
def test_rec_01_file_matches_raw(table: str) -> None:
    # Set by scripts/pipeline.py. Without it we do not know what was delivered: that is a failure.
    source = Path(os.environ["SOURCE_DIR"])
    with psycopg.connect(conninfo()) as connection, connection.cursor() as cursor:
        assert reconcile_file(cursor, table, source / f"{table}.csv") == []
