"""The "works on its own" scenario (principle 15): the plugin neither depends on nor names its consumer."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Iterator

from .report import Result, failed, not_run, passed
from .textio import read_text

CONSUMER = "filierai"
MANIFEST = ".claude-plugin/plugin.json"
# Tokens that contain the consumer's name but name the hub or the declaration file.
ALLOWED_TOKENS = re.compile(r"filierai-hub(?![\w-])|filierai\.ya?ml(?![\w-])", re.IGNORECASE)
CONSUMER_RE = re.compile(CONSUMER, re.IGNORECASE)
SKIPPED_DIRS = {".git", "node_modules", ".venv", "__pycache__"}
MAX_BYTES = 10_000_000


def _strings(value: Any) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield str(k)
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def check_manifest(root: Path) -> list[Result]:
    path = root / MANIFEST
    if not path.is_file():
        return [not_run("CONF-S1", f"{MANIFEST} not found: plugin dependencies not checked")]
    try:
        manifest = json.loads(read_text(path))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        return [failed("CONF-S1", f"manifest is not valid JSON: {exc}", MANIFEST)]
    deps = manifest.get("dependencies") if isinstance(manifest, dict) else None
    hits = [s for s in _strings(deps) if CONSUMER_RE.search(ALLOWED_TOKENS.sub("", s))]
    if hits:
        return [failed("CONF-S1", f"the plugin depends on its consumer: {', '.join(hits)}", MANIFEST)]
    return [passed("CONF-S1", "the manifest declares no dependency on the consumer")]


def _files(root: Path, excluded: set[str]) -> Iterator[tuple[str, Path]]:
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIPPED_DIRS)
        for name in sorted(filenames):
            path = Path(dirpath) / name
            rel = path.relative_to(root).as_posix()
            if rel not in excluded:
                yield rel, path


def _names_consumer(text: str) -> bool:
    return bool(CONSUMER_RE.search(ALLOWED_TOKENS.sub("", text)))


def _decode(data: bytes) -> str | None:
    """Decode text in UTF-8, UTF-16 with a byte order mark, or a single-byte encoding.

    Returns None for binary content: NUL bytes without a UTF-16 byte order mark.
    """
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16", errors="replace")
    if b"\x00" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("latin-1")  # the consumer's name is ASCII in any single-byte encoding


def check_names(root: Path, excluded: set[str]) -> list[Result]:
    """Scan file paths, symbolic link targets and text contents for the consumer's name.

    Files too large to read are reported as not run, never counted as clean.
    """
    out: list[Result] = []
    unread: list[str] = []
    for rel, path in _files(root, excluded):
        if _names_consumer(rel):
            out.append(failed("CONF-S2", "a file or folder name names the consumer", rel))
        if path.is_symlink():
            if _names_consumer(os.readlink(path)):
                out.append(failed("CONF-S2", "a symbolic link points to a name of the consumer", rel))
            continue  # a target inside the plugin is scanned as a file of its own
        if path.stat().st_size > MAX_BYTES:
            unread.append(rel)
            continue
        text = _decode(path.read_bytes())
        if text is None:
            continue  # binary file
        for number, line in enumerate(text.splitlines(), start=1):
            if _names_consumer(line):
                out.append(failed("CONF-S2", "the plugin names its consumer", f"{rel}:{number}"))
    if not out:
        out.append(passed("CONF-S2", "no file read names the consumer"))
    if unread:
        out.append(not_run("CONF-S2", f"files over {MAX_BYTES} bytes not read: {', '.join(unread)}"))
    return out


def check(root: Path, principles_copy: str) -> list[Result]:
    excluded = {"filierai.yml", principles_copy}
    return check_manifest(root) + check_names(root, excluded)
