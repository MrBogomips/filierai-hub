"""Check a product's domain knowledge base against the contract's format (capability C10, section 14).

CONF-K1: every entry has a valid file name, front matter and heading. CONF-K2: links between entries
resolve. CONF-K3: code references name an existing file and line. CONF-K4: entries whose referenced code
changed after they were last compared are recommendations; without the git history they are not run.
"""

from __future__ import annotations

import os
import posixpath
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .frontmatter import Document, FrontMatterError, parse, schema_errors
from .report import Result, failed, not_run, passed, recommended

DEFAULT_PATH = "docs/domain"
README = "README.md"
SCHEMA = "domain-entry.schema.json"
FILE_NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*\.md")
HEADING = re.compile(r"#[ \t]+\S")
# A fence may sit in a quote or a list item. An info string with a backtick makes the line a code span instead.
FENCE = re.compile(r"[ \t>]*(?:(?:[-*+]|\d+[.)])[ \t]+)*(`{3,}(?=[^`]*$)|~{3,})")
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)")
INLINE_LINK = re.compile(r"\]\(\s*<?([^\s)>]+)")
LINK_DEFINITION = re.compile(r"^ {0,3}\[[^\]]+\]:\s*<?([^\s>]+)", re.MULTILINE)
# Git exports these to its hooks: they would point the commands below at another folder or repository.
GIT_REPOSITORY_VARIABLES = {
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE", "GIT_SHALLOW_FILE", "GIT_GRAFT_FILE",
}


@dataclass(frozen=True)
class Entry:
    where: str  # path relative to the root
    doc: Document

    @property
    def references(self) -> list[str]:
        return self.doc.header.get("references") or []


def _entry_errors(path: Path, folder: Path) -> tuple[Document | None, list[str]]:
    """Return the document when it can be read far enough for the other checks, and its errors."""
    errors = []
    if path.parent != folder:
        errors.append("an entry sits directly in the folder of the base, not in a subfolder")
    if not FILE_NAME.fullmatch(path.name):
        errors.append("the file name is the identifier: lowercase ASCII letters and digits, with dashes")
    if not path.is_file():
        return None, errors + ["not a file, or a link to a file that does not exist"]
    try:
        doc = parse(path)
    except (FrontMatterError, UnicodeDecodeError) as exc:
        return None, errors + [str(exc)]
    schema = schema_errors(doc.header, SCHEMA)
    if any(e.startswith("commit:") and "is not of type 'string'" in e for e in schema):
        schema.append('commit: quote it, as in commit: "1234567"')
    if not HEADING.match(doc.body.lstrip()):
        errors.append("the body does not start with the name of the entry, as a heading `# Name`")
    return (None if schema else doc), errors + [f"schema: {e}" for e in schema]


def _without_code(body: str) -> str:
    """Drop fenced code blocks and code spans."""
    kept = []
    fence = None
    for line in body.splitlines():
        if fence:
            closing = line.strip(" \t>")
            if len(closing) >= len(fence) and not closing.strip(fence[0]):
                fence = None
            continue
        opening = FENCE.match(line)
        if opening:
            fence = opening.group(1)
        else:
            kept.append(CODE_SPAN.sub("", line))
    return "\n".join(kept)


def _entry_links(doc: Document, folder: str) -> set[str]:
    """Paths of the `.md` files of the base the body links to, relative to the folder of the base."""
    body = _without_code(doc.body)
    base = posixpath.normpath(folder)
    found = set()
    for target in INLINE_LINK.findall(body) + LINK_DEFINITION.findall(body):
        target = re.split(r"[#?]", target, maxsplit=1)[0]
        if ":" in target or target.startswith("/") or not target.endswith(".md"):
            continue
        path = posixpath.normpath(posixpath.join(base, target))
        if base != "." and path.startswith(base + "/"):
            found.add(path.removeprefix(base + "/"))
        elif base == "." and not path.startswith("../"):
            found.add(path)
    return found


def _check_links(entries: list[Entry], folder: str, names: set[str]) -> list[Result]:
    results = [
        failed("CONF-K2", f"link to {target}, which is not in the base", entry.where)
        for entry in entries
        for target in sorted(_entry_links(entry.doc, folder) - names)
    ]
    return results or [passed("CONF-K2", "every link between entries resolves")]


def _reference_error(root: Path, reference: str) -> str | None:
    name, _, line = reference.rpartition(":")
    path = root / name
    if not path.is_file():
        return f"reference {reference}: the file does not exist"
    count = len(path.read_bytes().splitlines())
    return f"reference {reference}: the file has {count} lines" if int(line) > count else None


def _check_references(root: Path, entries: list[Entry]) -> list[Result]:
    errors = [(e.where, _reference_error(root, ref)) for e in entries for ref in e.references]
    results = [failed("CONF-K3", error, where) for where, error in errors if error]
    return results or [passed("CONF-K3", f"{len(errors)} code references found")]


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = {k: v for k, v in os.environ.items() if k not in GIT_REPOSITORY_VARIABLES}
    return subprocess.run(["git", "--literal-pathspecs", "-C", str(root), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", check=False, env=env)


def _history_problem(root: Path) -> str | None:
    try:
        shallow = _git(root, "rev-parse", "--is-shallow-repository")
    except OSError:
        return "git is not available"
    if shallow.returncode != 0:
        return "the folder is not in a git repository that can be read"
    if shallow.stdout.strip() != "false":
        return "the clone does not have the full history (in GitHub Actions: fetch-depth: 0)"
    return None


def _changed(root: Path, since: str, name: str) -> bool:
    result = _git(root, "diff", "--quiet", "--no-ext-diff", "--no-textconv", since, "HEAD", "--", name)
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr.strip() or "git diff failed")
    return result.returncode == 1


def _check_entry_age(root: Path, entry: Entry) -> Result | None:
    """Compare the referenced files with the later of the entry's commit and the entry's own last change."""
    commit = entry.doc.header["commit"]
    if _git(root, "merge-base", "--is-ancestor", commit, "HEAD").returncode != 0:
        return not_run("CONF-K4", f"{entry.where}: commit {commit} is not in the history")
    names = sorted({ref.rpartition(":")[0] for ref in entry.references})
    untracked = [n for n in names if _git(root, "cat-file", "-e", f"HEAD:./{n}").returncode != 0]
    if untracked:
        return not_run("CONF-K4", f"{entry.where}: not committed in this repository: {', '.join(untracked)}")
    last_change = _git(root, "rev-list", "-1", "HEAD", "--", entry.where).stdout.strip()  # empty: never committed
    try:
        changed = [n for n in names if _changed(root, commit, n) and (not last_change or _changed(root, last_change, n))]
    except RuntimeError as exc:
        return not_run("CONF-K4", f"{entry.where}: {exc}")
    if not changed:
        return None
    return recommended("CONF-K4", f"compare the entry with the code again: {', '.join(changed)} changed since",
                       entry.where)


def _check_age(root: Path, entries: list[Entry]) -> list[Result]:
    referring = [e for e in entries if e.references]
    if not referring:
        return []
    problem = _history_problem(root)
    if problem:
        return [not_run("CONF-K4", f"changes of the referenced code not checked: {problem}")]
    results = [r for r in (_check_entry_age(root, e) for e in referring) if r]
    return results or [passed("CONF-K4", "no referenced file changed after its entry was compared")]


def check(root: Path, kb_path: str) -> list[Result]:
    folder = root / kb_path
    if not folder.is_dir():
        return [failed("CONF-K1", "folder of the domain knowledge base not found", kb_path)]
    files = sorted(p for p in folder.rglob("*.md") if p != folder / README)
    if not files:
        return [not_run("CONF-K1", f"no entry in {kb_path}")]
    results: list[Result] = []
    entries: list[Entry] = []
    for path in files:
        where = path.relative_to(root).as_posix()
        doc, errors = _entry_errors(path, folder)
        results += [failed("CONF-K1", error, where) for error in errors]
        if doc is not None:
            entries.append(Entry(where, doc))
    results = results or [passed("CONF-K1", f"{len(files)} entries match the format")]
    names = {p.name for p in folder.glob("*.md")}
    return results + _check_links(entries, kb_path, names) + _check_references(root, entries) + _check_age(root, entries)
