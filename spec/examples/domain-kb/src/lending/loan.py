"""Synthetic code that the example knowledge base refers to."""

from __future__ import annotations

MAX_OPEN_LOANS = 5


def may_borrow(open_loans: int) -> bool:
    return open_loans < MAX_OPEN_LOANS
