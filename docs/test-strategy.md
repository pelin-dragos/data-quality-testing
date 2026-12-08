# Test strategy

## What is at risk

| Risk | Consequence | Covered by |
|---|---|---|
| Rows lost or doubled between layers | wrong sales figures | REC-01 to REC-05, DQ-01, DQ-02 |
| A sale disappears because a reference is missing | revenue understated | DQ-13, DQ-03 |
| A transformation changes values | wrong reports that look plausible | REC-03 to REC-05, golden dataset |
| Source delivers broken or changed files | bad data loaded silently | header check, staging rejects, DQ-08, DQ-09 |
| Figures that contradict each other | loss of trust in the data | DQ-05, DQ-06, DQ-10 |
| Impossible values | wrong period or customer reports | DQ-04, DQ-07, DQ-12 |
| The same delivery processed twice | duplicated data | batches identified by content |
| A check stops detecting anything | false confidence | planted defects |

## Levels

| Level | What | Needs a database |
|---|---|---|
| Unit | Python: reading, generating, planting, result parsing | no |
| Data tests | dbt tests and file reconciliation on each run's data | yes |
| Integration | transformations on hand-written bad rows, golden dataset, damage tests | yes, own database per module |
| Planted defects | both directions: clean raises nothing, each defect raises its rules | yes |

## Test data

- Generated from a fixed seed, so every run sees the same bytes.
- Small hand-written files for bad rows, and a golden set whose expected tables were calculated by
  hand. Expected values are never produced by the code under test.
- No real or personal data.

## Severity

`error` blocks: the data cannot be trusted. `warn` is reported: suspicious but possible. The rule
table gives the reason for each.

## Exit criteria for a change

- Lint, types and format clean; unit and integration tests pass; line coverage at least 95%.
- Clean data raises no rule.
- Every planted defect raises exactly its listed rules. A change in what is detected needs a change
  in the catalogue, in the same pull request.

## Known limits

The defects and the rules have the same authors, and most rules existed before the defects. The
proof shows behaviour for these defect types only. Coverage is measured on the Python package, not
on SQL.
