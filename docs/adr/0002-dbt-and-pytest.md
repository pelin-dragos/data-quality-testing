# 0002. dbt for data tests, pytest for the rest

**Context.** Great Expectations, dbt tests or plain SQL with pytest were options. The project is meant to show SQL.

**Decision.** Transformations and data tests in dbt. Loading, file reconciliation, regression and the defect proof in pytest.

**Consequences.** One data testing tool, not two that overlap. No Great Expectations experience is shown. A small module turns dbt results into Allure cases.
