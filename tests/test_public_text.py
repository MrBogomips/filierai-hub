"""This repository is public: no working identifiers, local paths, Italian leftovers or AI attribution."""

from __future__ import annotations

import hashlib
import re
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SELF = Path(__file__).resolve()

FORBIDDEN = {
    "decision identifier": re.compile(r"\bQ\d{2,3}\b"),
    "requirement identifier": re.compile(r"\bR-[A-Z]{3}-\d+\b"),
    "local path": re.compile(r"/Users/|/private/tmp|/home/[a-z]+/|[A-Z]:\\\\Users"),
    "Italian text": re.compile(
        r"\b(della|delle|degli|perché|anche|sono|questo|quella|regole|scelta|deroga|revisore)\b", re.IGNORECASE
    ),
    "AI attribution": re.compile(
        r"claude\.ai|anthropic\.com|Co-Authored-By|Claude-Session|Generated with Claude|🤖", re.IGNORECASE
    ),
}


# Names of private working documents, kept as hash prefixes so that the names themselves stay out
# of this public repository. A dashed lowercase token whose SHA-256 starts with one of these fails.
PRIVATE_NAME_HASHES = {
    "0f7af93c624b03a1", "f46fb6757b8d0ed0", "dffbbc9209e2c98f", "ee294305d218a4f0", "7b5dee2598f61d87",
    "1f4e89ad1af4ec82", "2414c94d1a241465", "19aa87fb8546e703", "670e27b74c52037c",
}
DASHED_TOKEN = re.compile(r"[a-z]+(?:-[a-z]+)+")


def private_names(line: str) -> list[str]:
    hits = []
    for match in DASHED_TOKEN.finditer(line.lower()):
        token = match.group()
        parts = token.split("-")
        # Check every contiguous sub-token of two or more parts: "x-suite-piano-y" holds "suite-piano".
        for i in range(len(parts)):
            for j in range(i + 2, len(parts) + 1):
                candidate = "-".join(parts[i:j])
                if hashlib.sha256(candidate.encode()).hexdigest()[:16] in PRIVATE_NAME_HASHES:
                    hits.append(candidate)
    return hits


def tracked_files() -> list[Path]:
    try:
        out = subprocess.run(
            ["git", "ls-files", "-z"], cwd=REPO, capture_output=True, check=True, text=True
        ).stdout
        files = [REPO / name for name in out.split("\0") if name]
    except (OSError, subprocess.CalledProcessError):
        files = [p for p in REPO.rglob("*") if p.is_file() and ".git" not in p.parts and ".venv" not in p.parts]
    return [p for p in files if p.resolve() != SELF and p.is_file() and not p.is_symlink()]


def test_public_text_is_clean():
    problems = []
    for path in tracked_files():
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            for label, pattern in FORBIDDEN.items():
                if pattern.search(line):
                    problems.append(f"{path.relative_to(REPO)}:{number}: {label}: {line.strip()[:80]}")
            if private_names(line):
                problems.append(f"{path.relative_to(REPO)}:{number}: private working file name")
    if problems:
        pytest.fail("\n".join(problems))
