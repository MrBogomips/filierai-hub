"""The domain knowledge base of a product (contract, section 14, C10)."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
import yaml

from conftest import failing, statuses
from filierai_hub import domain_kb
from filierai_hub.cli import main
from filierai_hub.data import spec_dir
from filierai_hub.report import Status

EXAMPLE = spec_dir() / "examples" / "domain-kb"
KB = "docs/domain"
UNKNOWN_COMMIT = "0123456789abcdef0123456789abcdef01234567"


def git(root: Path, *args: str) -> str:
    command = ["git", "-C", str(root), "-c", "user.name=Test", "-c", "user.email=test@example.com",
               "-c", "commit.gpgsign=false", *args]
    return subprocess.run(command, capture_output=True, check=True, text=True).stdout.strip()


def commit_all(root: Path) -> str:
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "change")
    return git(root, "rev-parse", "HEAD")


def entry(root: Path, name: str, header: str = "type: concept", body: str = "# Name\n") -> Path:
    path = root / KB / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\n{header}\n---\n\n{body}", encoding="utf-8")
    return path


def rule(root: Path, commit: str, reference: str = "src/loan.py:1", body: str = "# Loan limit\n") -> Path:
    return entry(root, "loan-limit.md", f'type: rule\nreferences: ["{reference}"]\ncommit: "{commit}"', body)


@pytest.fixture
def product(tmp_path: Path) -> Path:
    """A product folder with one source file, outside git."""
    root = tmp_path / "product"
    (root / "src").mkdir(parents=True)
    (root / "src" / "loan.py").write_text("LIMIT = 5\n", encoding="utf-8")
    return root


@pytest.fixture
def repository(product: Path) -> Path:
    """The same product as a git repository with one commit."""
    git(product, "init", "-q")
    commit_all(product)
    return product


def check(root: Path, path: str = KB):
    return domain_kb.check(root, path)


def fails(root: Path, check_id: str) -> list[str | None]:
    return [r.where for r in failing(check(root)) if r.check == check_id]


# The example


def test_the_example_conforms_and_covers_every_type():
    results = check(EXAMPLE)
    assert failing(results) == []
    for number in (1, 2, 3):
        assert statuses(results, f"CONF-K{number}") == {Status.PASS}
    types = {yaml.safe_load(p.read_text(encoding="utf-8").split("---")[1])["type"] for p in (EXAMPLE / KB).glob("*.md")}
    assert types == {"concept", "rule", "process", "actor", "business-choice"}


# Entries (CONF-K1)


def test_a_minimal_entry_passes(product):
    entry(product, "loan.md")
    assert failing(check(product)) == []


@pytest.mark.parametrize("name", ["Loan.md", "loan_limit.md", "loan limit.md", "café.md"])
def test_the_file_name_is_an_identifier(product, name):
    entry(product, name)
    assert fails(product, "CONF-K1") == [f"{KB}/{name}"]


def test_an_entry_in_a_subfolder_fails(product):
    entry(product, "lending/loan.md")
    assert fails(product, "CONF-K1") == [f"{KB}/lending/loan.md"]


def test_the_readme_is_not_an_entry(product):
    entry(product, "loan.md")
    (product / KB / "README.md").write_text("About this folder.\n", encoding="utf-8")
    assert failing(check(product)) == []


@pytest.mark.parametrize("header", [
    "type: glossary",
    "title: Loan",
    'type: rule\ncommit: "4f2a9c1"',
    'type: rule\nreferences: ["src/loan.py:1"]',
    'type: rule\nreferences: ["src/loan.py"]\ncommit: "4f2a9c1"',
    'type: rule\nreferences: ["../loan.py:1"]\ncommit: "4f2a9c1"',
    'type: rule\nreferences: ["src/../../loan.py:1"]\ncommit: "4f2a9c1"',
    'type: rule\nreferences: ["/src/loan.py:1"]\ncommit: "4f2a9c1"',
    'type: rule\nreferences: ["src/loan.py:1"]\ncommit: "--output=x"',
    'type: rule\nreferences: ["src/loan.py:1"]\ncommit: 1234567',
])
def test_a_front_matter_outside_the_schema_fails(product, header):
    entry(product, "loan.md", header)
    results = failing(check(product))
    assert results and {r.check for r in results} == {"CONF-K1"}


def test_a_value_yaml_cannot_build_fails_and_the_other_entries_are_still_read(product):
    entry(product, "loan.md", "type: concept\ndate: 2026-02-30")
    entry(product, "member.md", "type: glossary")
    assert fails(product, "CONF-K1") == [f"{KB}/loan.md", f"{KB}/member.md"]


def test_an_entry_that_is_not_a_file_fails(product):
    entry(product, "member.md")
    (product / KB / "loan.md").mkdir()
    assert fails(product, "CONF-K1") == [f"{KB}/loan.md"]


def test_a_dangling_link_in_place_of_an_entry_fails(product):
    entry(product, "member.md")
    try:
        (product / KB / "loan.md").symlink_to("gone.md")
    except OSError:
        pytest.skip("symbolic links are not available")
    assert fails(product, "CONF-K1") == [f"{KB}/loan.md"]


def test_unknown_fields_are_ignored(product):
    entry(product, "loan.md", "type: concept\nx-owner: lending")
    assert failing(check(product)) == []


def test_a_file_without_front_matter_fails(product):
    entry(product, "loan.md").write_text("# Loan\n", encoding="utf-8")
    assert fails(product, "CONF-K1") == [f"{KB}/loan.md"]


@pytest.mark.parametrize("body", ["", "Text first.\n\n# Loan\n", "## Loan\n", "#\n", "#Loan\n"])
def test_the_body_starts_with_the_name_of_the_entry(product, body):
    entry(product, "loan.md", body=body)
    assert fails(product, "CONF-K1") == [f"{KB}/loan.md"]


# Links (CONF-K2)


@pytest.mark.parametrize("link", [
    "[M](member.md)", "[M](./member.md#duties)", '[M](member.md "A member")', "[M](<member.md>)", "[M][m]\n\n[m]: member.md",
    "[M](../domain/member.md)", "[M](../adr/0001.md)", "[M](https://example.com/x.md)", "[M](notes.txt)",
    "`[M](missing.md)`", "```\n[M](missing.md)\n```", "``a ` [M](missing.md)``",
    "1. Step:\n\n    ```\n    [M](missing.md)\n    ```", "- ```\n  [M](missing.md)\n  ```",
    "````md\n```\n[M](missing.md)\n```\n[M](missing.md)\n````", "~~~\n```\n[M](missing.md)\n~~~",
])
def test_links_that_resolve_or_leave_the_base_pass(product, link):
    entry(product, "member.md")
    entry(product, "loan.md", body=f"# Loan\n\n{link}\n")
    assert failing(check(product)) == []


@pytest.mark.parametrize("link", [
    "[M](missing.md)", "[M](missing.md#duties)", "[M](Member.md)", "[M][m]\n\n[m]: missing.md", "[M](sub/member.md)",
    "[M](../domain/missing.md)", "```inline``` text\n\n[M](missing.md)", "```\ncode\n```\n\n[M](missing.md)",
])
def test_a_link_to_a_missing_entry_fails(product, link):
    entry(product, "member.md")
    entry(product, "loan.md", body=f"# Loan\n\n{link}\n")
    assert fails(product, "CONF-K2") == [f"{KB}/loan.md"]


def test_links_that_leave_the_base_are_not_checked_when_the_base_is_the_root(product):
    entry(product, "loan.md", body="# Loan\n\n[M](../adr/0001.md)\n")
    assert failing(check(product / KB, ".")) == []


# Code references (CONF-K3)


@pytest.mark.parametrize("reference", ["src/missing.py:1", "src/loan.py:2", "src:1"])
def test_a_reference_to_a_missing_file_or_line_fails(product, reference):
    rule(product, UNKNOWN_COMMIT, reference)
    assert fails(product, "CONF-K3") == [f"{KB}/loan-limit.md"]


# Entries to compare again (CONF-K4)


def test_a_reference_unchanged_since_the_commit_passes(repository):
    rule(repository, git(repository, "rev-parse", "HEAD"))
    commit_all(repository)
    assert statuses(check(repository), "CONF-K4") == {Status.PASS}


def test_a_reference_changed_after_the_entry_is_a_recommendation(repository):
    rule(repository, git(repository, "rev-parse", "HEAD"))
    commit_all(repository)
    (repository / "src" / "loan.py").write_text("LIMIT = 6\n", encoding="utf-8")
    commit_all(repository)
    [result] = [r for r in check(repository) if r.check == "CONF-K4"]
    assert result.status is Status.RECOMMENDED
    assert result.where == f"{KB}/loan-limit.md" and "src/loan.py" in result.message


def test_code_and_entry_changed_in_the_same_commit_pass(repository):
    """A squash merge puts both in one commit, after the commit the entry names."""
    base = git(repository, "rev-parse", "HEAD")
    (repository / "src" / "loan.py").write_text("LIMIT = 6\n", encoding="utf-8")
    rule(repository, base)
    commit_all(repository)
    assert statuses(check(repository), "CONF-K4") == {Status.PASS}


def test_a_commit_that_is_not_there_is_not_run(repository):
    rule(repository, UNKNOWN_COMMIT)
    commit_all(repository)
    assert statuses(check(repository), "CONF-K4") == {Status.NOT_RUN}


def test_a_commit_of_an_unmerged_branch_is_not_run(repository):
    main = git(repository, "rev-parse", "--abbrev-ref", "HEAD")
    git(repository, "checkout", "-q", "-b", "side")
    (repository / "src" / "loan.py").write_text("LIMIT = 6\n", encoding="utf-8")
    side = commit_all(repository)
    git(repository, "checkout", "-q", main)
    rule(repository, side)
    commit_all(repository)
    assert statuses(check(repository), "CONF-K4") == {Status.NOT_RUN}


def test_a_referenced_file_that_is_not_committed_is_not_run(repository):
    (repository / "src" / "new.py").write_text("LIMIT = 5\n", encoding="utf-8")
    rule(repository, git(repository, "rev-parse", "HEAD"), "src/new.py:1")
    [result] = [r for r in check(repository) if r.check == "CONF-K4"]
    assert result.status is Status.NOT_RUN and "src/new.py" in result.message


def test_the_repository_a_git_hook_exports_does_not_mislead(repository, monkeypatch):
    """Git sets GIT_DIR for the hooks of a linked worktree; -C would then name the top of the tree."""
    app = repository / "app"
    (app / "src").mkdir(parents=True)
    (app / "src" / "loan.py").write_text("LIMIT = 5\n", encoding="utf-8")
    base = commit_all(repository)
    rule(app, base)
    commit_all(repository)
    (app / "src" / "loan.py").write_text("LIMIT = 6\n", encoding="utf-8")
    commit_all(repository)
    monkeypatch.setenv("GIT_DIR", str(repository / ".git"))
    assert statuses(check(app), "CONF-K4") == {Status.RECOMMENDED}


def test_a_shallow_clone_is_not_run(repository, tmp_path):
    rule(repository, git(repository, "rev-parse", "HEAD"))
    commit_all(repository)
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "-q", "--depth", "1", repository.as_uri(), str(clone))
    [result] = [r for r in check(clone) if r.check == "CONF-K4"]
    assert result.status is Status.NOT_RUN and "history" in result.message


def test_a_folder_outside_git_is_not_run(product):
    rule(product, UNKNOWN_COMMIT)
    assert failing(check(product)) == []
    assert statuses(check(product), "CONF-K4") == {Status.NOT_RUN}


def test_a_base_in_a_subfolder_of_the_repository(repository):
    """A product inside a larger repository: paths are relative to the given root."""
    app = repository / "apps" / "library"
    (app / "src").mkdir(parents=True)
    (app / "src" / "loan.py").write_text("LIMIT = 5\n", encoding="utf-8")
    base = commit_all(repository)
    rule(app, base)
    commit_all(repository)
    assert statuses(check(app), "CONF-K4") == {Status.PASS}
    (app / "src" / "loan.py").write_text("LIMIT = 6\n", encoding="utf-8")
    commit_all(repository)
    assert statuses(check(app), "CONF-K4") == {Status.RECOMMENDED}


# Command


def test_a_missing_folder_fails_and_an_empty_one_is_not_run(product):
    assert [r.status for r in check(product)] == [Status.FAIL]
    (product / KB).mkdir(parents=True)
    assert [r.status for r in check(product)] == [Status.NOT_RUN]


def test_the_command_reads_the_default_folder(product, capsys):
    entry(product, "loan.md")
    assert main(["check", "domain-kb", "--root", str(product)]) == 0
    entry(product, "loan.md", "type: glossary")
    capsys.readouterr()
    assert main(["check", "domain-kb", "--root", str(product), "--path", KB, "--format", "yaml"]) == 1
    assert yaml.safe_load(capsys.readouterr().out)["findings"][0]["rule"] == "CONF-K1"
