"""Checks on the plugin's declaration file, filierai.yml (contract capability C8)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from .data import versions
from .frontmatter import schema_errors
from .report import Result, failed, not_run, passed
from .taxonomy import node_ids, retired_nodes
from .textio import leaves, read_text

FILE = "filierai.yml"
SCHEMA = "filierai.schema.json"


@dataclass(frozen=True)
class Declaration:
    data: dict[str, Any]

    @property
    def skills(self) -> dict[str, dict[str, Any]]:
        return self.data.get("skills") or {}


def load(root: Path) -> tuple[Declaration | None, list[Result]]:
    """Read and validate the declaration. Returns it only when it is valid (CONF-D1)."""
    path = root / FILE
    if not path.is_file():
        return None, [failed("CONF-D1", f"{FILE} not found at the plugin root", FILE)]
    if leaves(root, path):
        return None, [failed("CONF-D1", f"{FILE} is a link to a file outside the plugin, which is installed without "
                                        "it: keep the file in the plugin", FILE)]
    try:
        data = yaml.safe_load(read_text(path))
    except (yaml.YAMLError, ValueError) as exc:
        return None, [failed("CONF-D1", f"{FILE} is not valid YAML: {exc}", FILE)]
    if not isinstance(data, dict):
        return None, [failed("CONF-D1", f"{FILE} is not a mapping", FILE)]
    errors = schema_errors(data, SCHEMA)
    if errors:
        hint = f' (quote versions, e.g. contract: "{versions().contract}")' if any("is not of type 'string'" in e for e in errors) else ""
        return None, [failed("CONF-D1", f"schema: {e}{hint}", FILE) for e in errors]
    return Declaration(data), [passed("CONF-D1", f"{FILE} matches the schema")]


def _check_versions(decl: Declaration) -> list[Result]:
    v = versions()
    out = []
    for check, field, expected in (
        ("CONF-D2", "contract", v.contract),
        ("CONF-D3", "principles", v.principles),
        ("CONF-D4", "taxonomy", v.taxonomy),
    ):
        declared = decl.data[field]
        if declared == expected:
            out.append(passed(check, f"{field} {declared}"))
        else:
            out.append(
                failed(
                    check,
                    f"declares {field} {declared}, but hub {v.hub} carries {field} {expected}; "
                    f"pin the hub release that carries {field} {declared}, or update the plugin",
                    FILE,
                )
            )
    return out


def _check_nodes(decl: Declaration, taxonomy_ok: bool) -> list[Result]:
    if not taxonomy_ok:
        return [not_run("CONF-D5", "declared taxonomy version differs from the hub's: nodes not checked")]
    known = node_ids()
    retired = retired_nodes()
    out = []
    for skill, entry in decl.skills.items():
        for node in entry.get("nodes") or []:
            if node in retired:
                moved = f"; declare {retired[node]} instead" if retired[node] else ""
                out.append(failed("CONF-D5", f"skill {skill}: taxonomy node {node!r} is retired{moved}", FILE))
            elif node not in known:
                out.append(failed("CONF-D5", f"skill {skill}: unknown taxonomy node {node!r}", FILE))
    return out or [passed("CONF-D5", "every declared node is an active node of the taxonomy")]


def _check_skill_folders(root: Path, decl: Declaration) -> list[Result]:
    out = []
    for skill in decl.skills:
        rel = f"skills/{skill}/SKILL.md"
        if not (root / rel).is_file():
            out.append(failed("CONF-D6", f"skill {skill} is declared but {rel} does not exist", rel))
    return out or [passed("CONF-D6", f"{len(decl.skills)} declared skills found")]


def _check_capability_rules(decl: Declaration) -> list[Result]:
    out = []
    owners: dict[str, str] = {}
    for skill, entry in decl.skills.items():
        caps = set(entry["capabilities"])
        prefixes = entry.get("rule_prefixes") or []
        if "C1" not in caps:
            out.append(failed("CONF-D7", f"skill {skill}: C1 (tailoring) is mandatory for every skill", FILE))
        if "C2" in caps and not prefixes:
            out.append(failed("CONF-D8", f"skill {skill}: declares C2 but no rule_prefixes", FILE))
        if prefixes and "C2" not in caps:
            out.append(failed("CONF-D8", f"skill {skill}: has rule_prefixes but does not declare C2", FILE))
        for prefix in prefixes:
            if prefix in owners:
                out.append(
                    failed("CONF-D9", f"rule prefix {prefix} declared by both {owners[prefix]} and {skill}", FILE)
                )
            owners[prefix] = skill
    writers = [skill for skill, entry in decl.skills.items() if "C10" in entry["capabilities"]]
    if len(writers) > 1:
        out.append(failed("CONF-D11", f"C10 declared by {', '.join(writers)}: only the skill that writes the domain "
                                      "knowledge base declares it", FILE))
    checks = {"CONF-D7": "every skill declares C1", "CONF-D8": "C2 and rule_prefixes agree",
              "CONF-D9": "rule prefixes are unique",
              "CONF-D11": "at most one skill declares C10"}
    failing = {r.check for r in out}
    return out + [passed(c, msg) for c, msg in checks.items() if c not in failing]


def _check_deviations(decl: Declaration) -> list[Result]:
    out = []
    for i, d in enumerate(decl.data.get("known_deviations") or []):
        skill, cap = d["skill"], d["capability"]
        if skill not in decl.skills:
            out.append(failed("CONF-D10", f"known_deviations[{i}]: skill {skill} is not declared", FILE))
        elif cap not in decl.skills[skill]["capabilities"]:
            out.append(failed("CONF-D10", f"known_deviations[{i}]: skill {skill} does not declare {cap}", FILE))
    return out or [passed("CONF-D10", "every known deviation names a declared skill and capability")]


def check(root: Path) -> tuple[Declaration | None, list[Result]]:
    decl, results = load(root)
    if decl is None:
        skipped = [not_run(f"CONF-D{i}", "declaration missing or invalid") for i in range(2, 12)]
        return None, results + skipped
    version_results = _check_versions(decl)
    taxonomy_ok = all(r.check != "CONF-D4" or r.status.value == "pass" for r in version_results)
    results += version_results
    results += _check_nodes(decl, taxonomy_ok)
    results += _check_skill_folders(root, decl)
    results += _check_capability_rules(decl)
    results += _check_deviations(decl)
    return decl, results
