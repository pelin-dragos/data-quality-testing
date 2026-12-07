# CI/CD

One workflow, `.github/workflows/ci.yml`.

| Job | What it does | Pull request | `main` and nightly |
|---|---|---|---|
| Lint and type-check | Ruff, format check, mypy | yes | yes |
| Tests (Python 3.12, 3.13, 3.14) | full pipeline on generated data, dbt documentation, unit and integration tests with a 95% coverage gate | yes | yes |
| Planted defects | each defect raises exactly its rules, clean data raises none | yes | yes |
| Publish report | Allure report and dbt documentation to the `gh-pages` branch | no | yes, from `main` only |

The nightly run starts at 04:29 UTC. It catches what changes without a commit, such as an action
or runner image update, and checks that the date rules still hold on a new day.

## The report

- Site root: Allure report with one case per data test, one per delivered file (REC-01) and one
  per planted defect. A dbt warning shows as passed and carries the tag `dbt-warn`.
- `dbt/`: model documentation and lineage graph, one self-contained page.
- On failure, the run's artifacts keep the Allure results, dbt logs and database logs for 14 days.

## Safety choices

- Actions are pinned by commit SHA; the Allure archive is checked against a SHA-256.
- The default token permission is read-only. Only the publish job can write, and only it keeps a
  token for pushing. Checkouts do not store credentials.
- No secrets are used. The database password in `compose.yaml` protects a throwaway database that
  listens on the runner itself.
- Dependabot waits seven days after a release. New major versions of dbt-core and PostgreSQL are
  not proposed.

## Merge protection

`.github/rulesets/protect-main.json` requires a pull request, a linear history and the five
checks above (not the publish job). A ruleset file does nothing by itself: it was applied to the
repository through the GitHub API on 2026-12-07, and a change to the file must be applied again.
