"""This repository is public: no working identifiers, local paths, Italian leftovers or AI attribution."""

from __future__ import annotations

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
    "working file name": re.compile(
        r"filierai-workspace|harness-engineering-decisions|suite-contratto|principi-comuni|"
        r"suite-tassonomia|plugin-harness-formati|suite-scenari|suite-piano|suite-hub-brief"
    ),
    "Italian text": re.compile(
        r"\b(della|delle|degli|perché|anche|sono|questo|quella|regole|scelta|deroga|revisore)\b", re.IGNORECASE
    ),
    "AI attribution": re.compile(
        r"claude\.ai|anthropic\.com|Co-Authored-By|Claude-Session|Generated with Claude|🤖", re.IGNORECASE
    ),
}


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
    if problems:
        pytest.fail("\n".join(problems))
