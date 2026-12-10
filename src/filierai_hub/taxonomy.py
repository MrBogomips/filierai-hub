"""Taxonomy: load the node files, generate the consumer copy, check a copy, render the tables."""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

from .data import spec_dir, versions
from .frontmatter import Document, FrontMatterError, parse, schema_errors
from .report import Result, failed, passed
from .textio import first_difference, normalize, read_text

INDEX = "index.yml"
README = "README.md"
NODE_SCHEMA = "taxonomy-node.schema.json"
TABLES_BEGIN = "<!-- generated:nodes:begin -->"
TABLES_END = "<!-- generated:nodes:end -->"
RETIRED = "retired"
NODE_ID = re.compile(r"[a-z]+(\.[a-z0-9]+(-[a-z0-9]+)*)*")


def source_dir() -> Path:
    return spec_dir() / "taxonomy"


def node_files(folder: Path) -> list[Path]:
    """Node files of a taxonomy folder: every `*.md` except the README."""
    return sorted(p for p in folder.glob("*.md") if p.name != README)


@lru_cache(maxsize=1)
def _source_nodes() -> tuple[Document, ...]:
    return tuple(parse(p) for p in node_files(source_dir()))


def load_nodes(folder: Path | None = None) -> list[Document]:
    """Nodes of a folder; the hub's own source is read once per run."""
    if folder is None:
        return list(_source_nodes())
    return [parse(p) for p in node_files(folder)]


def is_retired(header: dict) -> bool:
    return header.get("status") == RETIRED


def node_ids() -> set[str]:
    """Identifiers of the active nodes: a retired node keeps its file and is no longer a node to declare."""
    return {d.header["id"] for d in load_nodes() if not is_retired(d.header)}


def retired_nodes() -> dict[str, str | None]:
    """Retired nodes, each with the node that replaces it, if any."""
    return {d.header["id"]: d.header.get("replaced_by") for d in load_nodes() if is_retired(d.header)}


def retirement_errors(docs: list[Document]) -> list[str]:
    """Errors around retired nodes: a replacement that is not an active node, an active node leaning on a retired one."""
    errors: list[str] = []
    retired = {d.header.get("id") for d in docs if is_retired(d.header)}
    active = {d.header.get("id") for d in docs} - retired
    for d in docs:
        replaced_by = d.header.get("replaced_by")
        if is_retired(d.header):
            if replaced_by is not None and replaced_by not in active:
                errors.append(f"{d.path.name}: replaced_by {replaced_by!r} is not an active node")
            continue
        if replaced_by is not None:
            errors.append(f"{d.path.name}: replaced_by is set on a node that is not retired")
        if d.header.get("parent") in retired:
            errors.append(f"{d.path.name}: parent {d.header['parent']!r} is retired")
        for cond in d.header.get("skip_if") or []:
            ref = cond.split(" ", 1)[0]
            if ref in retired:
                errors.append(f"{d.path.name}: skip_if refers to retired node {ref!r}")
    return errors


def option_errors(docs: list[Document]) -> list[str]:
    """Errors in options: `recommended` outside the options, a skip condition on a value the node does not offer."""
    errors: list[str] = []
    options = {d.header.get("id"): d.header.get("options") or [] for d in docs}
    for d in docs:
        recommended = d.header.get("recommended")
        if recommended is not None and recommended not in options[d.header.get("id")]:
            errors.append(f"{d.path.name}: recommended {recommended!r} is not one of the options")
        for cond in d.header.get("skip_if") or []:
            ref, _, value = cond.split(" ", 2)
            if options.get(ref) and value not in options[ref]:
                errors.append(f"{d.path.name}: skip_if compares {ref} with {value!r}, which is not one of its options")
    return errors


def validate_source() -> list[str]:
    """Errors in the taxonomy source: schema, file name, parent links, unique ids."""
    errors: list[str] = []
    docs = []
    for path in node_files(source_dir()):
        try:
            docs.append(parse(path))
        except (FrontMatterError, UnicodeDecodeError) as exc:
            errors.append(f"{path.name}: {exc}")
    ids = {d.header.get("id") for d in docs}
    for d in docs:
        errors += [f"{d.path.name}: {e}" for e in schema_errors(d.header, NODE_SCHEMA)]
        node_id = d.header.get("id")
        if d.path.stem != node_id:
            errors.append(f"{d.path.name}: file name differs from id {node_id!r}")
        parent = d.header.get("parent")
        if parent is not None and parent not in ids:
            errors.append(f"{d.path.name}: parent {parent!r} is not a node")
        for cond in d.header.get("skip_if") or []:
            ref = cond.split(" ", 1)[0]
            if ref not in ids:
                errors.append(f"{d.path.name}: skip_if refers to unknown node {ref!r}")
    return errors + option_errors(docs) + retirement_errors(docs)


def index_data() -> dict:
    v = versions()
    return {
        "generated_from": {"hub": v.hub, "taxonomy": v.taxonomy},
        "notice": "Generated by filierai-hub. Do not edit: regenerate with `filierai-hub generate taxonomy`.",
        "nodes": [p.stem for p in node_files(source_dir())],
    }


def render_index() -> str:
    return yaml.safe_dump(index_data(), sort_keys=False, allow_unicode=True)


def _without_hub(index: dict) -> dict:
    """The index as compared: everything except the hub version."""
    generated_from = {k: v for k, v in (index.get("generated_from") or {}).items() if k != "hub"}
    return {**index, "generated_from": generated_from}


def _previous_copy_files(out: Path) -> list[Path]:
    """Files of a previous copy in `out`: its index and the nodes the index lists.

    Raises ValueError when `out` holds anything that is not recognizably a previous copy,
    so that generation never deletes unrelated files.
    """
    if not out.is_dir():
        raise ValueError(f"{out} exists and is not a folder")
    if not any(out.iterdir()):
        return []
    index_path = out / INDEX
    try:
        index = yaml.safe_load(read_text(index_path)) if index_path.is_file() else None
    except (yaml.YAMLError, UnicodeDecodeError):
        index = None
    if not isinstance(index, dict) or "generated_from" not in index or not isinstance(index.get("nodes"), list):
        raise ValueError(f"{out} is not empty and is not a generated taxonomy copy: refusing to overwrite it")
    # Delete only files this hub would generate: a listed name must be a node of the source,
    # which also rules out paths, so nothing outside `out` or written by hand is touched.
    generated = {p.stem for p in node_files(source_dir())}
    base = out.resolve()
    listed = [
        out / f"{node}.md"
        for node in index["nodes"]
        if isinstance(node, str) and NODE_ID.fullmatch(node) and node in generated
    ]
    return [index_path] + [p for p in listed if p.is_file() and p.resolve().parent == base]


def write_copy(out: Path) -> None:
    """Write the consumer copy into `out`, replacing a previous copy and nothing else."""
    if out.exists():
        for path in _previous_copy_files(out):
            path.unlink()
    out.mkdir(parents=True, exist_ok=True)
    for src in node_files(source_dir()):
        (out / src.name).write_text(normalize(read_text(src)), encoding="utf-8", newline="\n")
    (out / INDEX).write_text(render_index(), encoding="utf-8", newline="\n")


def _rel(root: Path, path: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def _check_index(root: Path, folder: Path) -> list[Result]:
    index_path = folder / INDEX
    where = _rel(root, index_path)
    if not index_path.is_file():
        return [failed("CONF-T1", "taxonomy copy has no index; generate it with `filierai-hub generate taxonomy`", where)]
    try:
        index = yaml.safe_load(read_text(index_path)) or {}
        declared = str(index["generated_from"]["taxonomy"])
    except (yaml.YAMLError, KeyError, TypeError, UnicodeDecodeError):
        return [failed("CONF-T1", "index lacks generated_from.taxonomy", where)]
    expected = versions().taxonomy
    if declared != expected:
        return [
            failed(
                "CONF-T1",
                f"copy is taxonomy {declared}, this hub carries taxonomy {expected}; "
                "pin the hub release that matches, or regenerate the copy",
                where,
            )
        ]
    if not isinstance(index, dict) or _without_hub(index) != _without_hub(index_data()):
        return [failed("CONF-T1", "index differs from the one this hub generates; regenerate the copy", where)]
    return [passed("CONF-T1", f"taxonomy copy declares taxonomy {expected} and its index matches")]


def _copy_files(folder: Path) -> dict[str, Path]:
    """Every entry of the copy folder except the index, whatever its type."""
    return {p.name: p for p in folder.iterdir() if p.name != INDEX}


def _check_nodes(root: Path, folder: Path) -> list[Result]:
    source = {p.name: p for p in node_files(source_dir())}
    copy = _copy_files(folder)
    results: list[Result] = []
    for name in sorted(source.keys() - copy.keys()):
        results.append(failed("CONF-T2", "node missing from the copy", _rel(root, folder / name)))
    for name in sorted(copy.keys() - source.keys()):
        results.append(failed("CONF-T2", "file not in the taxonomy source", _rel(root, folder / name)))
    for name in sorted(source.keys() & copy.keys()):
        expected = normalize(read_text(source[name]))
        try:
            actual = normalize(read_text(copy[name]))
        except (UnicodeDecodeError, IsADirectoryError, PermissionError):
            results.append(failed("CONF-T2", "node is not UTF-8 text", _rel(root, copy[name])))
            continue
        if actual != expected:
            line = first_difference(actual, expected)
            results.append(failed("CONF-T2", "node differs from the source", f"{_rel(root, copy[name])}:{line}"))
    if not results:
        results.append(passed("CONF-T2", f"{len(source)} nodes match the source"))
    return results


def check_copy(root: Path, copy_path: str) -> list[Result]:
    folder = root / copy_path
    if not folder.is_dir():
        return [failed("CONF-T1", "taxonomy copy folder not found", copy_path)]
    index_results = _check_index(root, folder)
    return index_results + _check_nodes(root, folder)


def _cell(value: object) -> str:
    if value is None:
        return "—"
    if isinstance(value, bool):
        return "yes" if value else "no"
    return str(value).replace("|", "\\|")


def render_tables() -> str:
    """Markdown tables of the active second-level nodes, one per branch, in source order of branches."""
    docs = [d for d in load_nodes() if not is_retired(d.header)]
    branches = [d for d in docs if d.header["level"] == 1]
    order = [b.header["id"] for b in sorted(branches, key=lambda d: d.header.get("order", 0))]
    by_branch: dict[str, list[Document]] = {b: [] for b in order}
    for d in docs:
        if d.header["level"] == 2:
            by_branch[d.header["parent"]].append(d)
    titles = {b.header["id"]: b.header.get("title", b.header["id"]) for b in branches}
    parts = []
    for i, branch in enumerate(order, start=1):
        parts.append(f"### {i}. `{branch}` · {titles[branch]}\n")
        parts.append("| Node | Type | Guiding question | Structural category | Plugin | Skill | Planned |")
        parts.append("|------|------|------------------|---------------------|--------|-------|---------|")
        for d in sorted(by_branch[branch], key=lambda d: d.header.get("order", 0)):
            h = d.header
            parts.append(
                f"| `{h['id']}` | {h['type']} | {_cell(h['question'])} | {_cell(h['structural_category'])} "
                f"| {_cell(h['plugin'])} | {_cell(h['skill'])} | {_cell(h['planned'])} |"
            )
        parts.append("")
    return "\n".join(parts)


def readme_with_tables(readme: str) -> str:
    start = readme.index(TABLES_BEGIN) + len(TABLES_BEGIN)
    end = readme.index(TABLES_END)
    return readme[:start] + "\n\n" + render_tables() + "\n" + readme[end:]
