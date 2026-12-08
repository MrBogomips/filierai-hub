# Data modeling rules

| ID | Severity | Rule | Applies to | Variants | Verified by |
|---|---|---|---|---|---|
| DM-S1 | medium | Every context names its upstream and downstream neighbors. | context maps | — | reviewer |
| DM-T1 | high | An aggregate is changed only through its root. | aggregates | — | `model-tests` |
