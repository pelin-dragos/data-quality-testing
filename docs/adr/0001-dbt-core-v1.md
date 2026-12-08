# 0001. dbt Core 1.12, not dbt v2

**Context.** dbt v2 is the default for new installations (December 2026). The documentation pages read then did not list PostgreSQL among its supported adapters.

**Decision.** Use dbt Core 1.12 with dbt-postgres. Dependabot does not propose a major dbt-core upgrade.

**Consequences.** The project stays on an older line. Revisit when v2 supports PostgreSQL.
