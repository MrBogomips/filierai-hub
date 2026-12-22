"""Length of the descriptions of skills and agents (contract, section 15).

Every installed description is loaded in every session, in a limited space. A description over the
limit is a recommendation (CONF-A1), which does not fail the run.
"""

from __future__ import annotations

import re
from pathlib import Path

from .frontmatter import FrontMatterError, parse
from .report import Result, not_run, passed, recommended
from .textio import normalize, read_text

CHECK = "CONF-A1"
MAX_CHARACTERS = 600
PLAIN_LINE = re.compile(r"---\n(?:(?!---\n).*\n)*?description:[ \t]+([^\s\"'|>].*(?:\n[ \t]+\S.*)*)\n")


def _files(root: Path) -> list[Path]:
    return sorted((root / "skills").glob("*/SKILL.md")) + sorted((root / "agents").rglob("*.md"))


def _description(path: Path) -> str | None:
    try:
        value = parse(path).header.get("description")
    except UnicodeDecodeError:
        return None
    except FrontMatterError:
        # A colon in an unquoted description is not valid YAML, yet plugin hosts accept it: read the line as it is.
        line = PLAIN_LINE.match(normalize(read_text(path)))
        return re.sub(r"\s*\n\s*", " ", line.group(1)).strip() if line else None
    return value if isinstance(value, str) else None


def check(root: Path) -> list[Result]:
    results: list[Result] = []
    unread: list[str] = []
    measured = 0
    for path in _files(root):
        rel = path.relative_to(root).as_posix()
        text = _description(path) if path.is_file() else None
        if text is None:
            unread.append(rel)
            continue
        measured += 1
        if len(text) > MAX_CHARACTERS:
            results.append(recommended(CHECK, f"description of {len(text)} characters: at most {MAX_CHARACTERS} "
                                              "are recommended", rel))
    if measured and not results:
        results.append(passed(CHECK, f"{measured} descriptions of at most {MAX_CHARACTERS} characters"))
    if unread:
        results.append(not_run(CHECK, f"no description could be read in: {', '.join(unread)}"))
    return results
