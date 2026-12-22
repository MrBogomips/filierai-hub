"""Generate the plugins' copy of the common principles and check it against the source."""

from __future__ import annotations

from pathlib import Path

from .data import spec_dir, versions
from .report import Result, failed, passed
from .textio import first_difference, normalize, read_text

BEGIN = "<!-- portable:begin -->"
END = "<!-- portable:end -->"
DEFAULT_COPY_PATH = "PRINCIPLES.md"  # fixed by the contract, section 10


def portable_text() -> str:
    """Return the part of the source that plugins carry, without the markers."""
    source = normalize(read_text(spec_dir() / "principles.md"))
    try:
        start = source.index(BEGIN) + len(BEGIN)
        end = source.index(END, start)
    except ValueError as exc:
        raise RuntimeError("spec/principles.md lacks the portable markers") from exc
    return source[start:end].strip("\n") + "\n"


def hub_line(hub: str, principles: str) -> str:
    return f"<!-- Generated from filierai-hub {hub} (principles {principles}). Do not edit. -->"


def render_copy() -> str:
    v = versions()
    return f"{hub_line(v.hub, v.principles)}\nPrinciples version: {v.principles}\n\n{portable_text()}"


def write_copy(out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_copy(), encoding="utf-8", newline="\n")


def _without_hub_line(text: str) -> str:
    """Drop the first line, which carries the hub version: a new hub release with the
    same principles must not invalidate the copy."""
    _, _, rest = normalize(text).partition("\n")
    return rest


def check_copy(root: Path, copy_path: str) -> list[Result]:
    path = root / copy_path
    if not path.is_file():
        return [
            failed(
                "CONF-P1",
                f"principles copy not found; generate it with "
                f"`filierai-hub generate principles --out {copy_path}`",
                copy_path,
            )
        ]
    if not path.resolve().is_relative_to(root.resolve()):
        return [failed("CONF-P1", "the principles copy is a link to a file outside the plugin, which is installed "
                                  "without it: keep a copy in the plugin", copy_path)]
    results = [passed("CONF-P1", f"principles copy present at {copy_path}")]
    try:
        actual = _without_hub_line(read_text(path))
    except UnicodeDecodeError:
        return results + [failed("CONF-P2", "principles copy is not UTF-8 text", copy_path)]
    expected = _without_hub_line(render_copy())
    if actual == expected:
        return results + [passed("CONF-P2", f"principles copy matches principles {versions().principles}")]
    line = first_difference(actual, expected) + 1  # +1 for the dropped hub line
    return results + [
        failed(
            "CONF-P2",
            f"principles copy differs from principles {versions().principles} of this hub; "
            "regenerate it, or pin the hub release it was generated from",
            f"{copy_path}:{line}",
        )
    ]
