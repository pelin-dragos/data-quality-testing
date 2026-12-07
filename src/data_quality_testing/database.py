"""Connection settings shared with compose.yaml and dbt/profiles.yml."""

import os


def conninfo(dbname: str | None = None) -> str:
    port = os.environ.get("DB_PORT", "15432")
    password = os.environ.get("DB_PASSWORD", "local-only-password")
    name = dbname or os.environ.get("DB_NAME", "shop")
    return f"host=127.0.0.1 port={port} dbname={name} user=shop password={password}"
