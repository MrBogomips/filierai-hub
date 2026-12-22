"""Check results and their rendering as text or as the contract's findings block."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable

import yaml

SEVERITY = "high"


class Status(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    NOT_RUN = "not_run"
    DEVIATION = "deviation"  # a failure the plugin declared in known_deviations: reported, not failing
    RECOMMENDED = "recommended"  # something the contract strongly recommends and the plugin lacks: reported, not failing


@dataclass(frozen=True)
class Result:
    """One outcome of one check. A check that fails in several places yields several results."""

    check: str
    status: Status
    message: str
    where: str | None = None


def passed(check: str, message: str) -> Result:
    return Result(check, Status.PASS, message)


def failed(check: str, message: str, where: str | None = None) -> Result:
    return Result(check, Status.FAIL, message, where)


def not_run(check: str, reason: str) -> Result:
    return Result(check, Status.NOT_RUN, reason)


def deviation(check: str, message: str, where: str | None = None) -> Result:
    return Result(check, Status.DEVIATION, message, where)


def recommended(check: str, message: str, where: str | None = None) -> Result:
    return Result(check, Status.RECOMMENDED, message, where)


def has_failures(results: Iterable[Result]) -> bool:
    return any(r.status is Status.FAIL for r in results)


def exit_code(results: Iterable[Result]) -> int:
    return 1 if has_failures(results) else 0


_LABEL = {Status.PASS: "PASS", Status.FAIL: "FAIL", Status.NOT_RUN: "NOT RUN", Status.DEVIATION: "KNOWN",
          Status.RECOMMENDED: "ADVICE"}


def render_text(results: list[Result], header: str) -> str:
    lines = [header, ""]
    for r in results:
        where = f" ({r.where})" if r.where else ""
        lines.append(f"{_LABEL[r.status]:<8} {r.check:<8} {r.message}{where}")
    fails = sum(r.status is Status.FAIL for r in results)
    skipped = sum(r.status is Status.NOT_RUN for r in results)
    known = sum(r.status is Status.DEVIATION for r in results)
    advice = sum(r.status is Status.RECOMMENDED for r in results)
    verdict = "FAILED" if fails else "PASSED"
    counts = f"{fails} failed, {skipped} not run, {known} known deviations, {advice} recommendations"
    lines += ["", f"Result: {verdict} ({counts})"]
    return "\n".join(lines) + "\n"


def render_yaml(results: list[Result]) -> str:
    """Render the machine-readable block of the contract's report (C5), with source `check`."""
    findings = []
    for r in results:
        if r.status is Status.FAIL:
            findings.append(
                {
                    "n": len(findings) + 1,
                    "source": "check",
                    "severity": SEVERITY,
                    "rule": r.check,
                    "where": r.where,
                    "waived_by": None,
                    "message": r.message,
                }
            )
    block = {
        "findings": findings,
        "verdict": {"high": len(findings), "medium": 0, "low": 0},
        "not_run": sorted({r.check for r in results if r.status is Status.NOT_RUN}),
        "known_deviations": [
            {"rule": r.check, "where": r.where, "message": r.message}
            for r in results
            if r.status is Status.DEVIATION
        ],
        "recommendations": [
            {"rule": r.check, "where": r.where, "message": r.message}
            for r in results
            if r.status is Status.RECOMMENDED
        ],
    }
    return yaml.safe_dump(block, sort_keys=False, allow_unicode=True)
