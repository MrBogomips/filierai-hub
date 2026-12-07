from __future__ import annotations

import json

import pytest

from conftest import statuses
from filierai_hub import standalone
from filierai_hub.report import Status


def test_conformant_plugin_works_on_its_own(plugin):
    results = standalone.check(plugin(), "PRINCIPLES.md")
    assert statuses(results, "CONF-S1") == {Status.PASS}
    assert statuses(results, "CONF-S2") == {Status.PASS}


def test_dependency_on_consumer_fails(plugin):
    root = plugin()
    manifest = root / ".claude-plugin" / "plugin.json"
    data = json.loads(manifest.read_text())
    data["dependencies"] = [{"name": "filierai", "version": "^0.1"}]
    manifest.write_text(json.dumps(data))
    assert statuses(standalone.check(root, "PRINCIPLES.md"), "CONF-S1") == {Status.FAIL}


def test_missing_manifest_is_not_run(plugin):
    root = plugin()
    (root / ".claude-plugin" / "plugin.json").unlink()
    assert statuses(standalone.check(root, "PRINCIPLES.md"), "CONF-S1") == {Status.NOT_RUN}


def test_consumer_name_in_a_skill_fails_with_location(plugin):
    root = plugin()
    skill = root / "skills" / "writing-guide" / "SKILL.md"
    skill.write_text(skill.read_text() + "Hand the result to FilierAI.\n")
    [result] = [r for r in standalone.check(root, "PRINCIPLES.md") if r.check == "CONF-S2"]
    assert result.status is Status.FAIL
    assert result.where == "skills/writing-guide/SKILL.md:7"


def test_hub_and_declaration_names_are_allowed(plugin):
    root = plugin()
    workflow = root / ".github" / "workflows" / "ci.yml"
    workflow.parent.mkdir(parents=True)
    workflow.write_text("steps:\n  - uses: MrBogomips/filierai-hub@v0.1.0\n    # reads filierai.yml\n")
    assert statuses(standalone.check(root, "PRINCIPLES.md"), "CONF-S2") == {Status.PASS}


def test_binary_and_git_files_are_skipped(plugin):
    root = plugin()
    (root / "logo.png").write_bytes(b"\x89PNG\x00\xff filierai")
    (root / ".git").mkdir()
    (root / ".git" / "config").write_text("filierai\n")
    assert statuses(standalone.check(root, "PRINCIPLES.md"), "CONF-S2") == {Status.PASS}


@pytest.mark.parametrize(
    "name,data",
    [
        ("notes-utf16.txt", "Bridge to FilierAI\n".encode("utf-16")),
        ("notes-cp1252.txt", "Caf\xe9 bridge to filierai\n".encode("cp1252")),
    ],
)
def test_other_text_encodings_are_read(plugin, name, data):
    root = plugin()
    (root / name).write_bytes(data)
    assert statuses(standalone.check(root, "PRINCIPLES.md"), "CONF-S2") == {Status.FAIL}


def test_path_names_are_checked(plugin):
    root = plugin()
    folder = root / "docs" / "filierai-bridge"
    folder.mkdir(parents=True)
    (folder / "notes.md").write_text("nothing here\n")
    wheres = {r.where for r in standalone.check(root, "PRINCIPLES.md") if r.status is Status.FAIL}
    assert "docs/filierai-bridge/notes.md" in wheres


def test_symlink_to_consumer_name_fails(plugin):
    root = plugin()
    try:
        (root / "linked.md").symlink_to("filierai-notes.md")
    except OSError:
        pytest.skip("symbolic links not available")
    assert statuses(standalone.check(root, "PRINCIPLES.md"), "CONF-S2") == {Status.FAIL}


def test_oversized_file_is_reported_not_run(plugin, monkeypatch):
    root = plugin()
    monkeypatch.setattr(standalone, "MAX_BYTES", 10)
    (root / "big.md").write_text("x" * 20 + "\n")
    assert Status.NOT_RUN in statuses(standalone.check(root, "PRINCIPLES.md"), "CONF-S2")


@pytest.mark.parametrize("text", ["filierai-hub-bridge", "FilierAI-Hub_extra", "filierai.yml-backup"])
def test_allowed_tokens_do_not_hide_longer_names(plugin, text):
    root = plugin()
    (root / "notes.md").write_text(f"see {text}\n")
    assert statuses(standalone.check(root, "PRINCIPLES.md"), "CONF-S2") == {Status.FAIL}
