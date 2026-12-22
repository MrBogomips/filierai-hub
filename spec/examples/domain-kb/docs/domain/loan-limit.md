---
type: rule
references:
  - src/lending/loan.py:8
commit: "4f2a9c1"
---

# Loan limit

A [member](member.md) holds at most five open [loans](loan.md). The limit counts overdue loans too.
