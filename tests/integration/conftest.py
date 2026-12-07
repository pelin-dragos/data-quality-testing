"""Own database per test module, so that tests never touch the data of a pipeline run.

Needs the database of compose.yaml:  docker compose up --detach --wait
"""

import os
import subprocess
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import psycopg
import pytest

from data_quality_testing.database import conninfo
from data_quality_testing.load import load_directory

ROOT = Path(__file__).parents[2]


@dataclass(frozen=True)
class Warehouse:
    name: str
    target: Path

    def load(self, directory: Path) -> dict[str, int]:
        return load_directory(conninfo(self.name), directory)

    def query(self, statement: str) -> list[tuple[Any, ...]]:
        with psycopg.connect(conninfo(self.name)) as connection:
            return connection.execute(statement).fetchall()

    def dbt(
        self, command: str, *arguments: str, project: str = "dbt"
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["dbt", command, "--project-dir", project, "--profiles-dir", project,
             "--target-path", str(self.target), "--log-path", str(self.target / "logs"),
             *arguments],
            cwd=ROOT,
            env={**os.environ, "DB_NAME": self.name},
            capture_output=True,
            text=True,
            check=False,
        )  # fmt: skip


@pytest.fixture(scope="module")
def warehouse(
    request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory
) -> Iterator[Callable[[], Warehouse]]:
    name = f"it_{request.module.__name__.rsplit('.', 1)[-1]}"
    with psycopg.connect(conninfo("shop"), autocommit=True) as admin:

        def create() -> Warehouse:
            admin.execute(f"drop database if exists {name} with (force)")
            admin.execute(f"create database {name}")
            return Warehouse(name, tmp_path_factory.mktemp("dbt"))

        yield create
        admin.execute(f"drop database if exists {name} with (force)")
