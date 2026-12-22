from __future__ import annotations

from pathlib import Path

from conftest import failing, statuses
from filierai_hub import capabilities, declaration
from filierai_hub.report import Status

CHECKS_LIST = """---
checks:
  - id: model-tests
    run: "pytest tests/model"
    rules: [WG-S1]
---

# Checks
"""


def declare(root: Path, skill: str, caps: str, prefixes: str = "", deviations: str = "") -> None:
    text = (root / "filierai.yml").read_text(encoding="utf-8")
    entry = f"  {skill}:\n    capabilities: [C1]\n"
    assert entry in text
    extra = f"    rule_prefixes: [{prefixes}]\n" if prefixes else ""
    text = text.replace(entry, f"  {skill}:\n    capabilities: [{caps}]\n{extra}")
    (root / "filierai.yml").write_text(text + deviations, encoding="utf-8")


def run(root: Path):
    decl, results = declaration.check(root)
    assert failing(results) == [], failing(results)
    # only the results about the skill under test; the fixture's other skill is conformant
    return [r for r in capabilities.check(root, decl) if "writing-guide" in r.message or r.status is Status.NOT_RUN]


def refs(root: Path, skill: str) -> Path:
    path = root / "skills" / skill / "references"
    path.mkdir(parents=True, exist_ok=True)
    return path


def test_unlocated_capabilities_are_not_run(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C4, C5, C6, C10")
    results = run(root)
    for cap in ("C1", "C4", "C5", "C6", "C10"):
        assert statuses(results, f"CONF-{cap}") == {Status.NOT_RUN}


def test_c2_passes_with_a_catalog_naming_each_prefix(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C2", "WG-S")
    (refs(root, "writing-guide") / "rules.md").write_text("| WG-S1 | high | A rule. |\n", encoding="utf-8")
    assert statuses(run(root), "CONF-C2") == {Status.PASS}


def test_c2_fails_without_the_catalog(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C2", "WG-S")
    [result] = [r for r in run(root) if r.check == "CONF-C2"]
    assert result.status is Status.FAIL
    assert result.where == "skills/writing-guide/references/rules.md"


def test_c2_fails_when_a_prefix_has_no_rule(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C2", "WG-S, WG-T")
    (refs(root, "writing-guide") / "rules.md").write_text("| WG-S1 | high | A rule. |\n", encoding="utf-8")
    [result] = [r for r in run(root) if r.check == "CONF-C2"]
    assert result.status is Status.FAIL and "WG-T" in result.message


def test_c3_passes_with_an_index_linking_every_card(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C3")
    folder = refs(root, "writing-guide") / "patterns"
    folder.mkdir()
    (folder / "repository.md").write_text("# Repository\n", encoding="utf-8")
    (folder / "README.md").write_text("| [repository.md](repository.md) | WG-S1 |\n", encoding="utf-8")
    assert statuses(run(root), "CONF-C3") == {Status.PASS}


def test_c3_fails_on_a_card_missing_from_the_index(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C3")
    folder = refs(root, "writing-guide") / "patterns"
    folder.mkdir()
    (folder / "repository.md").write_text("# Repository\n", encoding="utf-8")
    (folder / "outbox.md").write_text("# Outbox\n", encoding="utf-8")
    (folder / "README.md").write_text("[repository.md](repository.md)\n", encoding="utf-8")
    [result] = [r for r in run(root) if r.check == "CONF-C3"]
    assert result.status is Status.FAIL and result.where.endswith("patterns/outbox.md")


def test_c3_fails_without_cards(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C3")
    folder = refs(root, "writing-guide") / "patterns"
    folder.mkdir()
    (folder / "README.md").write_text("No patterns.\n", encoding="utf-8")
    assert statuses(run(root), "CONF-C3") == {Status.FAIL}


def test_c7_passes_with_a_valid_list(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C7")
    (refs(root, "writing-guide") / "checks.md").write_text(CHECKS_LIST, encoding="utf-8")
    assert statuses(run(root), "CONF-C7") == {Status.PASS}


def test_c7_fails_on_an_invalid_list(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C7")
    (refs(root, "writing-guide") / "checks.md").write_text(CHECKS_LIST.replace('run: "pytest tests/model"\n', ""),
                                                          encoding="utf-8")
    assert statuses(run(root), "CONF-C7") == {Status.FAIL}


def test_c7_fails_on_duplicate_ids(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C7")
    entry = '  - id: model-tests\n    run: "pytest tests/model"\n    rules: [WG-S1]\n'
    (refs(root, "writing-guide") / "checks.md").write_text(CHECKS_LIST.replace(entry, entry * 2), encoding="utf-8")
    assert statuses(run(root), "CONF-C7") == {Status.FAIL}


DEVIATION = """known_deviations:
  - skill: writing-guide
    capability: C2
    reason: the catalog is not written yet
    closed_by: the first catalog release
"""


def test_a_known_deviation_turns_a_failure_into_a_deviation(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C2", "WG-S", DEVIATION)
    [result] = [r for r in run(root) if r.check == "CONF-C2"]
    assert result.status is Status.DEVIATION
    assert "the catalog is not written yet" in result.message


def test_a_known_deviation_does_not_hide_a_pass(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C2", "WG-S", DEVIATION)
    (refs(root, "writing-guide") / "rules.md").write_text("WG-S1\n", encoding="utf-8")
    assert statuses(run(root), "CONF-C2") == {Status.PASS}


def test_no_declaration_means_no_capability_checks():
    assert capabilities.check(Path("."), None) == []


def test_no_skill_declaring_c9_is_a_recommendation_not_a_failure(plugin):
    root = plugin()
    decl, _ = declaration.check(root)
    [result] = [r for r in capabilities.check(root, decl) if r.check == "CONF-C9"]
    assert result.status is Status.RECOMMENDED
    assert "principle 17" in result.message


def test_a_plugin_without_skills_gets_no_recommendation(plugin):
    root = plugin("empty")
    decl, _ = declaration.check(root)
    assert capabilities.check(root, decl) == []


def test_c9_fails_when_no_file_reads_the_variable(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C9")
    [result] = [r for r in run(root) if r.check == "CONF-C9"]
    assert result.status is Status.FAIL and "HARNESS_TRACE_DIR" in result.message


def test_c9_with_the_variable_read_is_not_run_never_passed(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C9")
    scripts = root / "skills" / "writing-guide" / "scripts"
    scripts.mkdir()
    (scripts / "trace.py").write_text('import os\nfolder = os.environ.get("HARNESS_TRACE_DIR")\n', encoding="utf-8")
    results = [r for r in capabilities.check(root, declaration.check(root)[0]) if r.check == "CONF-C9"]
    assert {r.status for r in results} == {Status.NOT_RUN}
    assert "check traces" in results[0].message


def test_the_declaration_and_documentation_do_not_count_as_reading_the_variable(plugin):
    root = plugin()
    declare(root, "writing-guide", "C1, C9", deviations="# HARNESS_TRACE_DIR\n")
    (root / "README.md").write_text("Set HARNESS_TRACE_DIR to get traces.\n", encoding="utf-8")
    (root / ".github").mkdir()
    (root / ".github" / "ci.yml").write_text("env: {HARNESS_TRACE_DIR: traces}\n", encoding="utf-8")
    assert statuses(run(root), "CONF-C9") == {Status.FAIL}
