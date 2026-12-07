# data-quality-testing

[![CI](https://github.com/pelin-dragos/data-quality-testing/actions/workflows/ci.yml/badge.svg)](https://github.com/pelin-dragos/data-quality-testing/actions/workflows/ci.yml)

**Reports:** [test results](https://pelin-dragos.github.io/data-quality-testing/) · [data lineage](https://pelin-dragos.github.io/data-quality-testing/dbt/)

Data and ETL quality testing of a small shop pipeline on PostgreSQL, with dbt and pytest.
All data is synthetic.

**Status:** stage 6 of 7 (CI/CD, see [docs/ci-cd.md](docs/ci-cd.md)). Rules: [docs/quality-rules.md](docs/quality-rules.md). Planted defects: [docs/defect-catalogue.md](docs/defect-catalogue.md).

## Run

Needs Docker and [uv](https://docs.astral.sh/uv/).

```
uv run python scripts/pipeline.py
```

It starts PostgreSQL on `127.0.0.1:15432`, generates synthetic data (seeded, 10,000 orders), loads
it, runs `dbt build`, and writes one Allure result per data test and per source file to `reports/allure-results`.
Use `--source DIR` to load your own `customers.csv`, `products.csv`, `orders.csv` and
`order_lines.csv`, or `--defect D03` to plant a defect (this empties the database first). Remove the database with `uv run python scripts/pipeline.py down`.

## Layers

| Schema | Content |
|---|---|
| `raw` | rows as delivered, all text, tagged with their load batch |
| `staging` | every raw row marked accepted, rejected or superseded; `rejects` keeps the reason |
| `marts` | customer and product dimensions, order and order line facts, daily sales |

## Loading rules

- A file is one batch, identified by its content. The same content again adds nothing, even if a
  different file was delivered in between.
- For one key, the valid row of the newest batch wins. A broken newer row is rejected and the
  older valid version stays.
- Inside one file, the last row of a duplicated key wins and the others are rejected.
- "Newest" means loaded last. An old file delivered late would win; the source has no version
  or update time that could tell otherwise.

## Check the code

```
uv run pytest
uv run ruff check
uv run ruff format --check
uv run mypy
docker compose up --detach --wait
uv run pytest tests/unit tests/integration -m "not defects" --cov   # coverage gate, 95%
uv run pytest -m defects tests/integration   # planted defects, several minutes
```

## Tooling note

dbt Core 1.12 is used on purpose. dbt v2 is available, but its documentation (read 2026-12-07)
did not list PostgreSQL among the supported adapters.
