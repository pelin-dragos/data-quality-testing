# 0004. The checks are tested by planting defects

**Context.** A data test that never failed proves nothing.

**Decision.** Plant one defect at a time and require exactly the listed rules to react; list the undetected ones.

**Consequences.** The slowest job of the pipeline. A new rule can change several expectations, which is reviewed.
