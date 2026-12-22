"""Presence checks for the declared capabilities (contract 0.5, sections 4, 5, 9 and 11).

The contract fixes where a skill keeps its rule catalog (C2), its pattern cards (C3) and
its list of executable checks (C7). Those three are checked here. Tailoring files (C1) live
in the user's project, and the contract fixes no location for the survey (C4), reviewer (C5)
and decisions (C6) formats: those are reported as not run, never as passed (principle 5).

Execution traces (C9) are strongly recommended, not mandatory (principle 17): a plugin none of
whose skills declares them gets a recommendation, which does not fail the run. A skill that
declares them fails when no code file of the plugin names the trace variable; the events
themselves are written at run time and are not checked here.

A failure on a capability the plugin lists in `known_deviations` for that skill is reported
as a known deviation, with the declared reason, and does not fail the run.
"""

from __future__ import annotations

import os
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path
from typing import Callable

from .declaration import Declaration
from .frontmatter import FrontMatterError, parse, schema_errors
from .report import Result, Status, deviation, failed, not_run, passed, recommended
from .standalone import MAX_BYTES, SKIPPED_DIRS, decode
from .textio import read_text
from .traces import VARIABLE

CATALOG = "references/rules.md"
PATTERNS = "references/patterns"
PATTERNS_INDEX = "README.md"
CHECKS = "references/checks.md"
CHECKS_SCHEMA = "checks-list.schema.json"
_NOT_CODE_DIRS = SKIPPED_DIRS | {".github"}
_NOT_CODE_SUFFIXES = {".md", ".markdown", ".txt", ".rst"}

_NOT_LOCATED = {
    "C1": "tailoring files are created in the user's project at first use, not in the plugin",
    "C4": "the contract fixes no location for the survey report format",
    "C5": "the contract fixes no location for the reviewer report format",
    "C6": "the contract fixes no location for the decisions register format",
    "C10": "the domain knowledge base lives in the product: run `filierai-hub check domain-kb` there",
}


def _skill_path(skill: str, rel: str) -> str:
    return f"skills/{skill}/{rel}"


def _read(root: Path, rel: str) -> str | None:
    path = root / rel
    if not path.is_file():
        return None
    try:
        return read_text(path)
    except UnicodeDecodeError:
        return None


def check_catalog(root: Path, skill: str, entry: dict) -> list[Result]:
    rel = _skill_path(skill, CATALOG)
    text = _read(root, rel)
    if text is None:
        return [failed("CONF-C2", f"skill {skill}: rule catalog not found or not UTF-8 text", rel)]
    missing = [p for p in entry.get("rule_prefixes") or [] if not re.search(rf"\b{re.escape(p)}[0-9]+\b", text)]
    if missing:
        return [failed("CONF-C2", f"skill {skill}: no rule in the catalog for prefix {', '.join(missing)}", rel)]
    return [passed("CONF-C2", f"skill {skill}: rule catalog found, with rules for every declared prefix")]


def check_patterns(root: Path, skill: str, _entry: dict) -> list[Result]:
    folder_rel = _skill_path(skill, PATTERNS)
    index_rel = f"{folder_rel}/{PATTERNS_INDEX}"
    index = _read(root, index_rel)
    if index is None:
        return [failed("CONF-C3", f"skill {skill}: pattern index not found or not UTF-8 text", index_rel)]
    cards = sorted(p.name for p in (root / folder_rel).glob("*.md") if p.name != PATTERNS_INDEX)
    if not cards:
        return [failed("CONF-C3", f"skill {skill}: no pattern card next to the index", folder_rel)]
    unlinked = [c for c in cards if not re.search(rf"(?<![\w.-]){re.escape(c)}\b", index)]
    if unlinked:
        return [failed("CONF-C3", f"skill {skill}: card not linked from the index", f"{folder_rel}/{c}")
                for c in unlinked]
    return [passed("CONF-C3", f"skill {skill}: {len(cards)} pattern cards, all linked from the index")]


def check_checks_list(root: Path, skill: str, _entry: dict) -> list[Result]:
    rel = _skill_path(skill, CHECKS)
    if not (root / rel).is_file():
        return [failed("CONF-C7", f"skill {skill}: list of checks not found", rel)]
    try:
        header = parse(root / rel).header
    except (FrontMatterError, UnicodeDecodeError) as exc:
        return [failed("CONF-C7", f"skill {skill}: {exc}", rel)]
    errors = schema_errors(header, CHECKS_SCHEMA)
    if errors:
        return [failed("CONF-C7", f"skill {skill}: schema: {e}", rel) for e in errors]
    counts = Counter(c["id"] for c in header["checks"])
    duplicates = sorted(i for i, n in counts.items() if n > 1)
    if duplicates:
        return [failed("CONF-C7", f"skill {skill}: duplicate check id {', '.join(duplicates)}", rel)]
    return [passed("CONF-C7", f"skill {skill}: {len(counts)} checks listed")]


@lru_cache(maxsize=None)
def names_trace_variable(root: Path) -> bool:
    """Whether a code file of the plugin names the trace variable.

    Documentation, the plugin's own CI and the declaration do not count: a plugin that only
    mentions the variable does not read it. The check finds the name, not the code that uses it.
    """
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in _NOT_CODE_DIRS]
        for name in filenames:
            path = Path(dirpath) / name
            if path.suffix.lower() in _NOT_CODE_SUFFIXES or path.relative_to(root).as_posix() == "filierai.yml":
                continue
            if not path.is_file() or path.stat().st_size > MAX_BYTES:
                continue
            text = decode(path.read_bytes())
            if text is not None and VARIABLE in text:
                return True
    return False


def check_traces(root: Path, skill: str, _entry: dict) -> list[Result]:
    if not names_trace_variable(root):
        return [failed("CONF-C9", f"skill {skill}: declares C9 but no code file of the plugin names {VARIABLE}",
                       "filierai.yml")]
    return [not_run("CONF-C9", f"skill {skill}: a code file of the plugin names {VARIABLE}; the events it writes are "
                               "not checked here: run it with the variable set, then `filierai-hub check traces`")]


_LOCATED: dict[str, Callable[[Path, str, dict], list[Result]]] = {
    "C2": check_catalog,
    "C3": check_patterns,
    "C7": check_checks_list,
    "C9": check_traces,
}


def _deviations(decl: Declaration) -> dict[tuple[str, str], str]:
    out = {}
    for d in decl.data.get("known_deviations") or []:
        out[(d["skill"], d["capability"])] = f"{d['reason']} (to be closed by: {d['closed_by']})"
    return out


def _as_deviation(results: list[Result], reason: str) -> list[Result]:
    return [
        deviation(r.check, f"{r.message}; known deviation: {reason}", r.where) if r.status is Status.FAIL else r
        for r in results
    ]


def check(root: Path, decl: Declaration | None) -> list[Result]:
    if decl is None:
        return []  # the declaration checks already report why nothing else ran
    deviations = _deviations(decl)
    results: list[Result] = []
    for skill, entry in decl.skills.items():
        for cap in sorted(set(entry["capabilities"]) & _LOCATED.keys()):
            outcome = _LOCATED[cap](root, skill, entry)
            reason = deviations.get((skill, cap))
            results += _as_deviation(outcome, reason) if reason else outcome
    declared = sorted({c for entry in decl.skills.values() for c in entry["capabilities"]})
    results += [not_run(f"CONF-{cap}", f"presence of {cap} not checked: {_NOT_LOCATED[cap]}")
                for cap in declared if cap in _NOT_LOCATED]
    if decl.skills and "C9" not in declared:
        results.append(recommended("CONF-C9", "no skill declares C9 (execution traces): principle 17 strongly "
                                              "recommends that a plugin shows how it works"))
    return sorted(results, key=lambda r: r.check)
