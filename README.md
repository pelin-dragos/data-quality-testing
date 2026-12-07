# data-quality-testing

Data and ETL quality testing of a small shop pipeline on PostgreSQL, with dbt and pytest.
All data is synthetic.

**Status:** stage 1 of 7 (foundation). One table is loaded and tested; the full guide comes later.

## Run

Needs Docker and [uv](https://docs.astral.sh/uv/).

```
uv run python scripts/pipeline.py
```

It starts PostgreSQL on `127.0.0.1:15432`, loads `data/customers.csv` into `raw.customers`, runs
`dbt build`, and writes one Allure result per dbt data test to `reports/allure-results`.
Remove the database with `uv run python scripts/pipeline.py down`.

## Check the code

```
uv run pytest
uv run ruff check
uv run ruff format --check
uv run mypy
```

## Tooling note

dbt Core 1.12 is used on purpose. dbt v2 is available, but its documentation (read 2026-12-07)
did not list PostgreSQL among the supported adapters.
