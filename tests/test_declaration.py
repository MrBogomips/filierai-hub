from __future__ import annotations

from pathlib import Path

import pytest

from conftest import failing, statuses
from filierai_hub import declaration
from filierai_hub.report import Status


def write_decl(root: Path, text: str) -> None:
    (root / "filierai.yml").write_text(text, encoding="utf-8")


BASE = 'contract: "0.5"\nprinciples: "0.5"\ntaxonomy: "0.7"\n'


def test_conformant_declaration_passes(plugin):
    _, results = declaration.check(plugin())
    assert failing(results) == []


def test_empty_plugin_passes(plugin):
    _, results = declaration.check(plugin("empty"))
    assert failing(results) == []


def test_missing_file_fails_and_skips_the_rest(plugin):
    root = plugin()
    (root / "filierai.yml").unlink()
    _, results = declaration.check(root)
    assert statuses(results, "CONF-D1") == {Status.FAIL}
    assert statuses(results, "CONF-D2") == {Status.NOT_RUN}


def test_invalid_yaml_fails(plugin):
    root = plugin()
    write_decl(root, "contract: [unclosed\n")
    _, results = declaration.check(root)
    assert statuses(results, "CONF-D1") == {Status.FAIL}


def test_unquoted_version_fails_with_hint(plugin):
    root = plugin("empty")
    write_decl(root, 'contract: 0.4\nprinciples: "0.5"\ntaxonomy: "0.7"\nskills: {}\n')
    _, results = declaration.check(root)
    [result] = [r for r in results if r.check == "CONF-D1"]
    assert result.status is Status.FAIL
    assert "quote versions" in result.message


@pytest.mark.parametrize(
    "field,check",
    [("contract", "CONF-D2"), ("principles", "CONF-D3"), ("taxonomy", "CONF-D4")],
)
def test_version_mismatch_fails(plugin, field, check):
    root = plugin("empty")
    text = (BASE + "skills: {}\n").replace(f'{field}: "0.', f'{field}: "9.')
    write_decl(root, text)
    _, results = declaration.check(root)
    assert statuses(results, check) == {Status.FAIL}


def test_taxonomy_mismatch_skips_node_check(plugin):
    root = plugin("empty")
    write_decl(root, BASE.replace('taxonomy: "0.7"', 'taxonomy: "0.5"') + "skills: {}\n")
    _, results = declaration.check(root)
    assert statuses(results, "CONF-D5") == {Status.NOT_RUN}


def test_unknown_node_fails(plugin):
    root = plugin()
    text = (root / "filierai.yml").read_text().replace("domain.contexts", "domain.nowhere")
    write_decl(root, text)
    _, results = declaration.check(root)
    assert statuses(results, "CONF-D5") == {Status.FAIL}


def test_retired_node_fails_and_names_its_replacement(plugin):
    root = plugin()
    write_decl(root, BASE + "skills:\n  writing-guide:\n    capabilities: [C1]\n    nodes: [tactical.persistence]\n")
    _, results = declaration.check(root)
    [result] = [r for r in results if r.check == "CONF-D5"]
    assert result.status is Status.FAIL
    assert "retired" in result.message and "persistence.data-access" in result.message


def test_missing_skill_folder_fails(plugin):
    root = plugin()
    (root / "skills" / "writing-guide" / "SKILL.md").unlink()
    _, results = declaration.check(root)
    [result] = [r for r in results if r.check == "CONF-D6"]
    assert result.where == "skills/writing-guide/SKILL.md"


def test_skill_without_c1_fails(plugin):
    root = plugin()
    text = (root / "filierai.yml").read_text().replace("capabilities: [C1]\n", "capabilities: [C4]\n")
    write_decl(root, text)
    _, results = declaration.check(root)
    assert statuses(results, "CONF-D7") == {Status.FAIL}


def test_c2_without_prefixes_fails(plugin):
    root = plugin()
    text = (root / "filierai.yml").read_text().replace("    rule_prefixes: [DM-S, DM-T]\n", "")
    write_decl(root, text)
    _, results = declaration.check(root)
    assert statuses(results, "CONF-D8") == {Status.FAIL}


def test_prefixes_without_c2_fail(plugin):
    root = plugin()
    text = (root / "filierai.yml").read_text().replace(
        "capabilities: [C1]\n", "capabilities: [C1]\n    rule_prefixes: [WG-A]\n"
    )
    write_decl(root, text)
    _, results = declaration.check(root)
    assert statuses(results, "CONF-D8") == {Status.FAIL}


def test_duplicate_prefix_across_skills_fails(plugin):
    root = plugin()
    text = (root / "filierai.yml").read_text().replace(
        "capabilities: [C1]\n", "capabilities: [C1, C2]\n    rule_prefixes: [DM-S]\n"
    )
    write_decl(root, text)
    _, results = declaration.check(root)
    assert statuses(results, "CONF-D9") == {Status.FAIL}


def test_c8_is_not_a_skill_capability(plugin):
    root = plugin()
    text = (root / "filierai.yml").read_text().replace("capabilities: [C1]\n", "capabilities: [C1, C8]\n")
    write_decl(root, text)
    _, results = declaration.check(root)
    assert statuses(results, "CONF-D1") == {Status.FAIL}


def test_skills_left_empty_is_accepted(plugin):
    root = plugin("empty")
    write_decl(root, BASE + "skills:\n")
    _, results = declaration.check(root)
    assert failing(results) == []


def test_decisions_register_may_name_another_plugin(plugin):
    root = plugin("empty")
    write_decl(root, BASE + "skills: {}\ndecisions_register: other-skills\n")
    _, results = declaration.check(root)
    assert failing(results) == []


def test_unknown_fields_are_ignored(plugin):
    root = plugin("empty")
    write_decl(root, BASE + "skills:\n  x:\n    capabilities: [C1]\n    known_deviations: []\nextra: 1\n")
    (root / "skills" / "x").mkdir(parents=True)
    (root / "skills" / "x" / "SKILL.md").write_text("x\n")
    _, results = declaration.check(root)
    assert failing(results) == []


def test_only_one_skill_declares_the_domain_knowledge_base(plugin):
    """A reader finds the folder of the base in the tailoring of that one skill."""
    root = plugin()
    path = root / "filierai.yml"
    text = path.read_text(encoding="utf-8").replace("capabilities: [C1]", "capabilities: [C1, C10]")
    path.write_text(text, encoding="utf-8")
    assert statuses(declaration.check(root)[1], "CONF-D11") == {Status.PASS}
    path.write_text(text.replace("C6, C7]", "C6, C7, C10]"), encoding="utf-8")
    [result] = failing(declaration.check(root)[1])
    assert result.check == "CONF-D11" and "data-modeling, writing-guide" in result.message
