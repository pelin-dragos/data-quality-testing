"""Connection settings shared with compose.yaml and dbt/profiles.yml."""

import os


def conninfo() -> str:
    port = os.environ.get("DB_PORT", "15432")
    password = os.environ.get("DB_PASSWORD", "local-only-password")
    return f"host=127.0.0.1 port={port} dbname=shop user=shop password={password}"
