# Contributing

1. Create a branch; `main` only changes through pull requests.
2. `uv sync`, then `uv run pre-commit install`.
3. Run the checks listed in the README.

## Adding a quality rule

1. Add it to `docs/quality-rules.md` with dimension, severity, owner and reason.
2. Write the dbt test as `dbt/tests/dq_NN_short_name.sql`. It returns the offending rows.
3. Add a defect it should catch to `src/data_quality_testing/defects.py` and to
   `docs/defect-catalogue.md` (a unit test keeps the two in step).
4. Run the planted defects: other expectations may change too.

Commit messages follow Conventional Commits.
