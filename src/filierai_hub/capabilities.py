"""Presence checks for the declared capabilities.

Contract 0.2 does not fix where, in a plugin repository, a skill keeps what each
capability requires (rule catalogs, pattern cards, check lists, report formats).
Until a contract version fixes those locations the checks are reported as not run,
never as passed (principle 5).
"""

from __future__ import annotations

from .declaration import Declaration
from .report import Result, not_run

_WHAT = {
    "C1": "tailoring files are created in the user's project at first use, not in the plugin",
    "C2": "contract 0.2 fixes no location for rule catalogs",
    "C3": "contract 0.2 fixes no location for pattern cards and their index",
    "C4": "contract 0.2 fixes no location for the survey report format",
    "C5": "contract 0.2 fixes no location for the reviewer report format",
    "C6": "contract 0.2 fixes no location for the decisions register format",
    "C7": "contract 0.2 fixes no location for the list of executable checks",
}


def check(decl: Declaration | None) -> list[Result]:
    if decl is None:
        return []  # the declaration checks already report why nothing else ran
    declared = sorted({c for entry in decl.skills.values() for c in entry["capabilities"]})
    return [not_run(f"CONF-{cap}", f"presence of {cap} not checked: {_WHAT[cap]}") for cap in declared]
