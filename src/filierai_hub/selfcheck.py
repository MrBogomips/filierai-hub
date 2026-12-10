"""Internal consistency of the hub: node files, scenario cards, generated tables, versions."""

from __future__ import annotations

from pathlib import Path

from . import taxonomy
from .data import data_root, spec_dir, versions
from .frontmatter import FrontMatterError, parse, schema_errors
from .textio import normalize, read_text

SCENARIO_SCHEMA = "scenario-card.schema.json"
SCENARIO_SECTIONS = (
    "The case",
    "The forces",
    "The choice",
    "Why not the neighboring variants",
    "When the variant would change",
    "Use cases",
    "What it proves",
)


def _scenario_errors(known: set[str]) -> list[str]:
    errors: list[str] = []
    retired = taxonomy.retired_nodes()
    ids = set()
    docs = []
    for path in sorted((spec_dir() / "scenarios").glob("*.md")):
        try:
            doc = parse(path)
        except (FrontMatterError, UnicodeDecodeError) as exc:
            errors.append(f"{path.name}: {exc}")
            continue
        docs.append(doc)
        errors += [f"{path.name}: {e}" for e in schema_errors(doc.header, SCENARIO_SCHEMA)]
        if doc.header.get("id") != path.stem:
            errors.append(f"{path.name}: file name differs from id {doc.header.get('id')!r}")
        ids.add(doc.header.get("id"))
        headings = [line[3:].strip() for line in doc.body.splitlines() if line.startswith("## ")]
        if headings != list(SCENARIO_SECTIONS):
            errors.append(f"{path.name}: sections must be, in order: {', '.join(SCENARIO_SECTIONS)}")
        for node in (doc.header.get("taxonomy") or {}):
            if node in retired:
                errors.append(f"{path.name}: taxonomy node {node!r} is retired; use {retired[node]!r}")
            elif node not in known:
                errors.append(f"{path.name}: unknown taxonomy node {node!r}")
    for doc in docs:
        for dep in (doc.header.get("depends_on") or []):
            if dep not in ids:
                errors.append(f"{doc.path.name}: depends_on {dep!r} is not a scenario")
    return errors


def _readme_path() -> Path:
    return taxonomy.source_dir() / taxonomy.README


def _tables_errors() -> list[str]:
    current = normalize(read_text(_readme_path()))
    if current != taxonomy.readme_with_tables(current):
        return ["spec/taxonomy/README.md: node tables are out of date; run `filierai-hub selfcheck --fix`"]
    return []


def _version_errors() -> list[str]:
    v = versions()
    expected = {
        "contract.md": f"Contract version {v.contract}.",
        "principles.md": f"Principles version {v.principles}.",
        "taxonomy/README.md": f"Taxonomy version {v.taxonomy}.",
        "efficiency-patterns.md": f"Part of contract {v.contract}.",
    }
    errors = []
    for rel, marker in expected.items():
        path = spec_dir() / rel
        if not path.is_file():
            errors.append(f"spec/{rel}: missing")
        elif marker not in read_text(path):
            errors.append(f"spec/{rel}: does not state {marker!r}")
    return errors


def run(fix: bool = False) -> list[str]:
    """Return the list of problems; with `fix`, regenerate the node tables first."""
    source_errors = taxonomy.validate_source()
    if source_errors:
        # Tables and scenario links depend on a valid taxonomy: report the source first.
        return source_errors + _version_errors()
    if fix:
        if not (data_root() / "pyproject.toml").is_file():
            return ["--fix needs a source checkout of the hub"]
        readme = normalize(read_text(_readme_path()))
        _readme_path().write_text(taxonomy.readme_with_tables(readme), encoding="utf-8", newline="\n")
    return _scenario_errors(taxonomy.node_ids()) + _tables_errors() + _version_errors()
