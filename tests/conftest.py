from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from filierai_hub.report import Result, Status

FIXTURES = Path(__file__).parent / "fixtures" / "plugins"


@pytest.fixture
def plugin(tmp_path: Path):
    """Copy a fixture plugin into a temporary folder and return its root."""

    def make(name: str = "conformant") -> Path:
        root = tmp_path / name
        shutil.copytree(FIXTURES / name, root)
        return root

    return make


def statuses(results: list[Result], check: str) -> set[Status]:
    return {r.status for r in results if r.check == check}


def failing(results: list[Result]) -> list[Result]:
    return [r for r in results if r.status is Status.FAIL]
