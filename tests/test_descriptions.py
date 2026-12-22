"""Length of the descriptions of skills and agents: a recommendation, never a failure (contract, section 15)."""

from __future__ import annotations

from pathlib import Path

from filierai_hub import descriptions
from filierai_hub.cli import main
from filierai_hub.report import Status


def write(root: Path, rel: str, description: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\nname: sample\ndescription: {description}\n---\n\n# Sample\n", encoding="utf-8")


def by_status(root: Path, status: Status):
    return [r for r in descriptions.check(root) if r.status is status]


def test_descriptions_within_the_limit_pass(plugin):
    root = plugin()
    write(root, "skills/writing-guide/SKILL.md", "x" * 600)
    assert {r.status for r in descriptions.check(root)} == {Status.PASS}


def test_a_long_skill_description_is_a_recommendation(plugin):
    root = plugin()
    write(root, "skills/writing-guide/SKILL.md", "x" * 601)
    [result] = by_status(root, Status.RECOMMENDED)
    assert result.check == "CONF-A1"
    assert result.where == "skills/writing-guide/SKILL.md"
    assert "601" in result.message and "600" in result.message


def test_a_long_agent_description_is_a_recommendation(plugin):
    root = plugin()
    write(root, "agents/reviewer.md", "x" * 601)
    assert [r.where for r in by_status(root, Status.RECOMMENDED)] == ["agents/reviewer.md"]


def test_the_length_is_counted_in_characters_of_the_value(plugin):
    root = plugin()
    write(root, "agents/reviewer.md", '"' + "è" * 600 + '"')
    assert by_status(root, Status.RECOMMENDED) == []


def test_a_description_that_cannot_be_read_is_not_run(plugin):
    root = plugin()
    write(root, "agents/no-description.md", "")
    (root / "agents" / "no-header.md").write_text("# Notes\n", encoding="utf-8")
    results = by_status(root, Status.NOT_RUN)
    assert len(results) == 1
    for name in ("no-description.md", "no-header.md"):
        assert f"agents/{name}" in results[0].message


def test_an_unquoted_colon_does_not_hide_the_length(plugin):
    """`description: Reviews: ...` is not valid YAML, yet plugin hosts load it."""
    root = plugin()
    write(root, "agents/long.md", "Reviews: " + "x" * 600)
    write(root, "agents/short.md", "Reviews: x")
    [result] = by_status(root, Status.RECOMMENDED)
    assert result.where == "agents/long.md" and "609" in result.message
    assert by_status(root, Status.NOT_RUN) == []


def test_continuation_lines_of_an_unquoted_description_count(plugin):
    root = plugin()
    write(root, "agents/long.md", "Reviews: x\n  " + "x" * 600)
    [result] = by_status(root, Status.RECOMMENDED)
    assert "611" in result.message


def test_an_agent_that_is_not_a_file_is_not_run(plugin):
    root = plugin()
    (root / "agents" / "reviewer.md").mkdir(parents=True)
    [result] = by_status(root, Status.NOT_RUN)
    assert "agents/reviewer.md" in result.message


def test_a_plugin_without_skills_and_agents_has_nothing_to_report(plugin):
    assert descriptions.check(plugin("empty")) == []


def test_the_command_shows_the_file_and_does_not_fail(plugin, capsys):
    root = plugin()
    write(root, "agents/reviewer.md", "x" * 601)
    assert main(["check", "plugin", "--root", str(root)]) == 0
    assert "(agents/reviewer.md)" in capsys.readouterr().out
