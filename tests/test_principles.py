from __future__ import annotations

import re

from conftest import FIXTURES, statuses
from filierai_hub import principles
from filierai_hub.data import versions
from filierai_hub.report import Status


def test_fixture_copies_are_current():
    expected = principles.render_copy()
    for name in ("conformant", "empty"):
        assert (FIXTURES / name / "PRINCIPLES.md").read_text(encoding="utf-8") == expected, (
            f"regenerate tests/fixtures/plugins/{name}/PRINCIPLES.md"
        )


def test_copy_header_states_versions():
    lines = principles.render_copy().splitlines()
    v = versions()
    assert lines[0] == f"<!-- Generated from filierai-hub {v.hub} (principles {v.principles}). Do not edit. -->"
    assert lines[1] == f"Principles version: {v.principles}"


def test_portable_text_has_eighteen_principles_and_no_consumer_name():
    text = principles.portable_text()
    numbered = [line for line in text.splitlines() if re.match(r"^\d+\. ", line)]
    assert len(numbered) == 18
    assert "## Visibility and efficiency" in text
    assert "filierai" not in text.lower()


def test_generated_copy_passes(plugin):
    results = principles.check_copy(plugin(), "PRINCIPLES.md")
    assert statuses(results, "CONF-P2") == {Status.PASS}


def test_missing_copy_fails(plugin):
    root = plugin()
    (root / "PRINCIPLES.md").unlink()
    assert statuses(principles.check_copy(root, "PRINCIPLES.md"), "CONF-P1") == {Status.FAIL}


def test_edited_copy_fails_with_line(plugin):
    root = plugin()
    path = root / "PRINCIPLES.md"
    path.write_text(path.read_text().replace("The person decides.", "The plugin decides."))
    [result] = [r for r in principles.check_copy(root, "PRINCIPLES.md") if r.check == "CONF-P2"]
    assert result.status is Status.FAIL
    line = int(result.where.rsplit(":", 1)[1])
    assert "The plugin decides." in path.read_text().splitlines()[line - 1]


def test_copy_from_another_hub_release_with_same_principles_passes(plugin):
    root = plugin()
    path = root / "PRINCIPLES.md"
    path.write_text(path.read_text().replace(f"filierai-hub {versions().hub}", "filierai-hub 0.0.9", 1))
    assert statuses(principles.check_copy(root, "PRINCIPLES.md"), "CONF-P2") == {Status.PASS}


def test_crlf_copy_passes(plugin):
    root = plugin()
    path = root / "PRINCIPLES.md"
    lf = path.read_bytes().replace(b"\r\n", b"\n")  # the checkout may already be CRLF
    path.write_bytes(lf.replace(b"\n", b"\r\n"))
    assert statuses(principles.check_copy(root, "PRINCIPLES.md"), "CONF-P2") == {Status.PASS}


def test_custom_copy_path(plugin):
    root = plugin()
    (root / "docs").mkdir()
    (root / "PRINCIPLES.md").rename(root / "docs" / "principles.md")
    assert statuses(principles.check_copy(root, "docs/principles.md"), "CONF-P2") == {Status.PASS}
