"""Locate the hub's specification data and read its versions."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml

_PACKAGE_DIR = Path(__file__).resolve().parent


@lru_cache(maxsize=1)
def data_root() -> Path:
    """Return the folder that holds `VERSION` and `spec/`.

    An installed wheel carries them under `_data`; an editable install or a
    source checkout reads them from the repository root.
    """
    bundled = _PACKAGE_DIR / "_data"
    if (bundled / "VERSION").is_file():
        return bundled
    repo_root = _PACKAGE_DIR.parents[1]
    if (repo_root / "VERSION").is_file() and (repo_root / "spec").is_dir():
        return repo_root
    raise RuntimeError("filierai-hub data not found: the package is incomplete")


def spec_dir() -> Path:
    return data_root() / "spec"


@dataclass(frozen=True)
class Versions:
    hub: str
    contract: str
    principles: str
    taxonomy: str


@lru_cache(maxsize=1)
def versions() -> Versions:
    hub = (data_root() / "VERSION").read_text(encoding="utf-8").strip()
    spec = yaml.safe_load((spec_dir() / "versions.yml").read_text(encoding="utf-8"))
    return Versions(
        hub=hub,
        contract=str(spec["contract"]),
        principles=str(spec["principles"]),
        taxonomy=str(spec["taxonomy"]),
    )
