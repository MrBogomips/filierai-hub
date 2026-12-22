"""Text helpers shared by the checks: UTF-8 reading, line-ending normalization, diff position."""

from __future__ import annotations

from pathlib import Path


def read_text(path: Path) -> str:
    """Read a file as UTF-8. Raises UnicodeDecodeError for other encodings."""
    return path.read_bytes().decode("utf-8")


def leaves(root: Path, path: Path) -> bool:
    """Whether the path, once its symbolic links are followed, is outside the root."""
    return not path.resolve().is_relative_to(root.resolve())


def normalize(text: str) -> str:
    """Normalize line endings so that a checkout with CRLF compares equal to the source."""
    return text.replace("\r\n", "\n").replace("\r", "\n").removeprefix("﻿")


def first_difference(actual: str, expected: str) -> int:
    """Return the 1-based line number of the first differing line."""
    a, e = actual.split("\n"), expected.split("\n")
    for i, (x, y) in enumerate(zip(a, e)):
        if x != y:
            return i + 1
    return min(len(a), len(e)) + 1
