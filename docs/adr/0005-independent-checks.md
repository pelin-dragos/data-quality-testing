# 0005. Reconciliation is written independently of the models

**Context.** A check that repeats the query of a model repeats its mistakes.

**Decision.** Compare layers row by row with except all in both directions, write aggregate checks differently from the models, and calculate golden results by hand.

**Consequences.** More SQL to maintain. Errors made before the first comparison (staging values) are only caught by the golden set.
