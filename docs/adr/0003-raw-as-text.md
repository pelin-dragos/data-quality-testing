# 0003. Raw data is text, and nothing is deleted

**Context.** A row rejected at load leaves no evidence that it was delivered.

**Decision.** Load every column as text, in batches identified by file content. Staging marks each row accepted, rejected or superseded.

**Consequences.** Storage grows with every delivery, and staging does the typing. Every row can be accounted for.
