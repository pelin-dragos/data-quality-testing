# data-quality-testing

[![CI](https://github.com/pelin-dragos/data-quality-testing/actions/workflows/ci.yml/badge.svg)](https://github.com/pelin-dragos/data-quality-testing/actions/workflows/ci.yml)

**Reports:** [test results](https://pelin-dragos.github.io/data-quality-testing/) · [data lineage](https://pelin-dragos.github.io/data-quality-testing/dbt/)

Data tested like software. A small shop pipeline loads CSV files into PostgreSQL, and automated
checks catch lost, duplicated, inconsistent or wrongly transformed data before it is used. The
checks are themselves tested: 21 defects are planted one at a time, and each must raise exactly the
rules listed for it. All data is synthetic.

## What it shows

- **13 data quality rules** with a dimension, severity, owner role and reason each
  ([rules](docs/quality-rules.md)).
- **Reconciliation across every layer**, row by row, not only counts and totals.
- **A proof that the checks detect things**, including the list of what they miss
  ([defect catalogue](docs/defect-catalogue.md)): 16 of 21 planted defects raise a rule, 5 do not.
- Idempotent loading, a rejects table with reasons, a golden dataset for transformation regression.

## Run it

Needs Docker and [uv](https://docs.astral.sh/uv/). One command:

```
uv run python scripts/pipeline.py
```

It starts PostgreSQL on `127.0.0.1:15432`, generates 10,000 orders from a fixed seed, loads them,
runs `dbt build`, and writes one Allure result per data test and per source file to
`reports/allure-results`. The exit code is not zero if any blocking rule fails.

| Command | Effect |
|---|---|
| `scripts/pipeline.py --defect D03` | empties the database and runs with one defect planted |
| `scripts/pipeline.py --source DIR` | loads `customers.csv`, `products.csv`, `orders.csv`, `order_lines.csv` from `DIR` |
| `scripts/pipeline.py down` | removes the database |

If port 15432 is taken, set `DB_PORT` (see `.env.example`).

## How it works

```
CSV files -> raw       as delivered, all text, tagged with a load batch
          -> staging   every row marked accepted, rejected (with reason) or superseded
          -> marts     customers, products, orders, order lines, daily sales
```

Loading rules:

- A file is one batch, identified by its content. The same content again adds nothing, even if a
  different file was delivered in between.
- For one key, the valid row of the newest batch wins. A broken newer row is rejected and the
  older valid version stays.
- Inside one file, the last row of a duplicated key wins and the others are rejected.

## Read the report

- Each case is one data test (`dq_..`, `rec_..`, or a dbt generic test) or one delivered file.
- Open a case to see the SQL that ran. Running it in the database lists the offending rows.
- A warning shows as passed with the tag `dbt-warn`: Allure has no warning outcome here.
- The planted-defect cases appear in the published report under `tests.integration`.
- To query the database: `docker compose exec db psql -U shop -d shop`.

## What it does not test, and why

| Not covered | Why |
|---|---|
| A value that is wrong but valid and consistent | needs a second source to compare with |
| Rows the source never sent | needs control totals from the source |
| A late old file overriding a newer one | the files carry no version or update time |
| Freshness | the files carry no delivery time |
| Streaming, big data engines, cloud warehouses, orchestration | out of scope: the subject is the checks |
| Performance of the database | one measurement is recorded, there is no performance test |

## Check the code

```
uv run ruff check
uv run ruff format --check
uv run mypy
uv run pytest                                                        # unit tests
docker compose up --detach --wait
uv run pytest tests/unit tests/integration -m "not defects" --cov    # coverage gate, 95%
uv run pytest -m defects tests/integration                           # planted defects, minutes
```

## Metrics

Measured, with the conditions, in [docs/metrics.md](docs/metrics.md). In short: 10,000 orders
(42,221 rows) load and build in under 10 s locally; pull request checks take about 3 minutes in CI.

## Documents

[Test strategy](docs/test-strategy.md) · [CI/CD](docs/ci-cd.md) · [Decisions](docs/adr) ·
[Contributing](CONTRIBUTING.md) · [License](LICENSE) (MIT)

dbt Core 1.12 is used on purpose: see [ADR 0001](docs/adr/0001-dbt-core-v1.md).
