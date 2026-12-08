# 0006. No orchestrator

**Context.** The pipeline has one schedule-free path: load, transform, test.

**Decision.** One Python script runs the steps; GitHub Actions schedules it.

**Consequences.** No retries, backfills or dependency graph across pipelines. These would justify a tool.
