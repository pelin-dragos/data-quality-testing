# Metrics

Measured on 2026-12-07 and 2026-12-08. Local machine: 32 logical processors, 31 GiB given to
Docker, Windows 11, PostgreSQL in memory (`tmpfs`). One sample unless stated; these are
observations, not a benchmark.

## Run time by volume (local, seconds)

| | 10,000 orders (3 runs) | 100,000 orders (1 run) |
|---|---|---|
| Rows delivered | 42,221 | 420,791 |
| Generate files | 0.1 | 0.9 |
| Load into raw | 0.7 to 0.8 | 7.2 |
| `dbt build`, wall clock | 8.4 to 9.3 | 17.5 |
| of which staging SQL | 1.8 to 1.9 | 7.8 |
| of which mart SQL | 0.3 | 0.7 |
| of which test SQL | 1.7 to 2.2 | 5.4 |
| File to raw reconciliation | 0.1 | 0.9 |

SQL times are summed over four parallel threads, so they can exceed their share of the wall clock.
All rows were reconciled with their files at both volumes.

## Rules

13 rules: 10 blocking, 3 warnings. Five reconciliation checks. Planted defects: 21; 12 stop the
run, 4 only warn, 5 raise nothing (the golden dataset catches 2 of those 5).

## CI (first runs on GitHub)

| What | Time |
|---|---|
| Pull request checks, start to finish | 2 min 56 s |
| `main` run including publishing, push to finish | 3 min 57 s |
| Tests job, per Python version | 76 to 88 s |
| Planted defects job | 2 min 46 s (about 6 min on the local machine) |

The published site is updated a little later, by GitHub's own Pages deployment.

**Flaky rate:** not stated. There are too few runs to say anything.

## Tests

Line coverage of the Python package: 99.5% (gate 95%). 79 unit and integration tests, of which 24
are planted-defect cases. 38 cases per pipeline run in the report, plus the 24.
