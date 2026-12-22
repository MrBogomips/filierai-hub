"""Several plugins in one repository: each is checked on its own, with its folder as the root."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from conftest import FIXTURES
from filierai_hub.cli import main

ACTION = Path(__file__).resolve().parents[1] / "action.yml"
EVENT = ('{"plugin": "sample-skills", "version": "1.0.0", "skill": "data-modeling", '
         '"start": "2026-12-10T09:30:00Z", "duration_ms": 12, "outcome": "ok"}\n')


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    """Two plugins side by side; the files around them name the consumer, which only a plugin must not do."""
    repo = tmp_path / "repository"
    for source, name in (("conformant", "one"), ("empty", "two")):
        shutil.copytree(FIXTURES / source, repo / "plugins" / name)
    (repo / "README.md").write_text("Plugins of the FilierAI suite.\n", encoding="utf-8")
    return repo


def check(repo: Path, plugin: str) -> int:
    return main(["check", "plugin", "--root", str(repo / "plugins" / plugin), "--format", "yaml"])


def test_each_plugin_passes_from_its_own_folder(repository):
    assert [check(repository, name) for name in ("one", "two")] == [0, 0]


def test_a_broken_plugin_does_not_fail_its_neighbor(repository, capsys):
    (repository / "plugins" / "one" / "skills" / "writing-guide" / "SKILL.md").unlink()
    assert check(repository, "two") == 0
    capsys.readouterr()
    assert check(repository, "one") == 1
    [finding] = yaml.safe_load(capsys.readouterr().out)["findings"]
    assert finding["where"] == "skills/writing-guide/SKILL.md"  # relative to the plugin root


def test_the_repository_root_is_not_a_plugin(repository):
    assert main(["check", "plugin", "--root", str(repository)]) == 1


@pytest.mark.parametrize("name, check_id", [("PRINCIPLES.md", "CONF-P1"), ("filierai.yml", "CONF-D1")])
def test_a_file_linked_from_outside_the_plugin_fails(repository, capsys, name, check_id):
    """The plugin is installed from its folder alone: a link that leaves it breaks there."""
    copy = repository / "plugins" / "one" / name
    shutil.move(copy, repository / name)
    try:
        copy.symlink_to(Path("..") / ".." / name)
    except OSError:
        pytest.skip("symbolic links are not available")
    assert check(repository, "one") == 1
    [finding] = yaml.safe_load(capsys.readouterr().out)["findings"]
    assert finding["rule"] == check_id and "outside" in finding["message"]


def run_action(repo: Path, **inputs: str) -> subprocess.CompletedProcess:
    """Run the last step of the action as the runner would, with this Python in place of the installed one."""
    script = yaml.safe_load(ACTION.read_text(encoding="utf-8"))["runs"]["steps"][-1]["run"]
    root = inputs.get("ROOT_INPUT", ".")
    env = {**os.environ, "HUB_PYTHON": sys.executable, "MODE": "plugin", "TAXONOMY_PATH": "", "TRACES_PATH": "",
           "DOMAIN_KB_PATH": "docs/domain", **inputs, "ROOT_INPUT": root, "ROOT": f"{repo}/{root}"}
    return subprocess.run(["bash", "-e", "-c", script], env=env, capture_output=True, text=True, cwd=repo)


needs_bash = pytest.mark.skipif(os.name == "nt", reason="bash on Windows may be the WSL launcher")


@needs_bash
@pytest.mark.parametrize("root", ["plugins/one", "./plugins/one", "plugins/one/"])
def test_the_action_checks_a_plugin_in_a_subfolder(repository, root):
    result = run_action(repository, ROOT_INPUT=root)
    assert result.returncode == 0, result.stdout + result.stderr


@needs_bash
def test_the_action_reads_traces_under_the_plugin_folder(repository):
    traces = repository / "plugins" / "one" / "traces"
    traces.mkdir()
    (traces / "sample-skills.jsonl").write_text(EVENT, encoding="utf-8", newline="\n")
    result = run_action(repository, MODE="traces", ROOT_INPUT="plugins/one", TRACES_PATH="traces")
    assert result.returncode == 0 and "1 events" in result.stdout, result.stdout + result.stderr


@needs_bash
def test_the_action_checks_a_domain_knowledge_base(repository):
    folder = repository / "apps" / "library" / "docs" / "domain"
    folder.mkdir(parents=True)
    (folder / "loan.md").write_text("---\ntype: concept\n---\n\n# Loan\n", encoding="utf-8")
    assert run_action(repository, MODE="domain-kb", ROOT_INPUT="apps/library").returncode == 0
    (folder / "loan.md").write_text("# Loan\n", encoding="utf-8")
    assert run_action(repository, MODE="domain-kb", ROOT_INPUT="apps/library").returncode == 1


@needs_bash
def test_the_action_rejects_a_root_outside_the_workspace(repository):
    assert run_action(repository, ROOT_INPUT="../elsewhere").returncode == 2
