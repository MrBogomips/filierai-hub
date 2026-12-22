"""Read and validate Markdown files with a YAML front matter."""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator, FormatChecker

from .data import spec_dir
from .textio import normalize, read_text


@dataclass(frozen=True)
class Document:
    path: Path
    header: dict[str, Any]
    body: str


class FrontMatterError(ValueError):
    pass


def parse(path: Path) -> Document:
    text = normalize(read_text(path))
    if not text.startswith("---\n"):
        raise FrontMatterError(f"{path.name}: missing YAML front matter")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise FrontMatterError(f"{path.name}: unterminated YAML front matter")
    try:
        header = yaml.safe_load(text[4:end]) or {}
    except (yaml.YAMLError, ValueError) as exc:  # ValueError: a value YAML cannot build, such as 2026-02-30
        raise FrontMatterError(f"{path.name}: invalid YAML front matter: {exc}") from exc
    if not isinstance(header, dict):
        raise FrontMatterError(f"{path.name}: front matter is not a mapping")
    return Document(path, header, text[end + 5 :])


@lru_cache(maxsize=None)
def validator(schema_name: str) -> Draft202012Validator:
    schema = json.loads(read_text(spec_dir() / "schemas" / schema_name))
    return Draft202012Validator(schema, format_checker=FormatChecker())


def schema_errors(instance: Any, schema_name: str) -> list[str]:
    """Return readable schema errors, each prefixed with the path of the offending field."""
    errors = sorted(validator(schema_name).iter_errors(instance), key=lambda e: list(e.absolute_path))
    out = []
    for e in errors:
        field = ".".join(str(p) for p in e.absolute_path) or "(root)"
        out.append(f"{field}: {e.message}")
    return out
