from __future__ import annotations

import json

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
