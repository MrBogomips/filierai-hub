"""The domain knowledge base of a product (contract, section 14, C10)."""

from __future__ import annotations

import shutil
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
    """A product repository with one source file and one commit."""
    root = tmp_path / "product"
    (root / "src").mkdir(parents=True)
    (root / "src" / "loan.py").write_text("LIMIT = 5\n", encoding="utf-8")
    git(tmp_path, "init", "-q", str(root))
    commit_all(root)
    return root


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


@pytest.mark.parametrize("name", ["Loan.md", "loan_limit.md", "loan limit.md", "prestito-più.md"])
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


def test_unknown_fields_are_ignored(product):
    entry(product, "loan.md", "type: concept\nx-owner: lending")
    assert failing(check(product)) == []


def test_a_file_without_front_matter_fails(product):
    entry(product, "loan.md").write_text("# Loan\n", encoding="utf-8")
    assert fails(product, "CONF-K1") == [f"{KB}/loan.md"]


@pytest.mark.parametrize("body", ["", "Text first.\n\n# Loan\n", "## Loan\n", "#\n"])
def test_the_body_starts_with_the_name_of_the_entry(product, body):
    entry(product, "loan.md", body=body)
    assert fails(product, "CONF-K1") == [f"{KB}/loan.md"]


# Links (CONF-K2)


@pytest.mark.parametrize("link", [
    "[M](member.md)", "[M](./member.md#duties)", '[M](member.md "A member")', "[M](<member.md>)", "[M][m]\n\n[m]: member.md",
    "[M](../domain/member.md)", "[M](../adr/0001.md)", "[M](https://example.com/x.md)", "[M](notes.txt)",
    "`[M](missing.md)`", "```\n[M](missing.md)\n```",
])
def test_links_that_resolve_or_leave_the_base_pass(product, link):
    entry(product, "member.md")
    entry(product, "loan.md", body=f"# Loan\n\n{link}\n")
    assert failing(check(product)) == []


@pytest.mark.parametrize("link", [
    "[M](missing.md)", "[M](missing.md#duties)", "[M](Member.md)", "[M][m]\n\n[m]: missing.md", "[M](sub/member.md)",
    "[M](../domain/missing.md)",
])
def test_a_link_to_a_missing_entry_fails(product, link):
    entry(product, "member.md")
    entry(product, "loan.md", body=f"# Loan\n\n{link}\n")
    assert fails(product, "CONF-K2") == [f"{KB}/loan.md"]


# Code references (CONF-K3)


@pytest.mark.parametrize("reference", ["src/missing.py:1", "src/loan.py:2", "src:1"])
def test_a_reference_to_a_missing_file_or_line_fails(product, reference):
    rule(product, UNKNOWN_COMMIT, reference)
    assert fails(product, "CONF-K3") == [f"{KB}/loan-limit.md"]


# Entries to compare again (CONF-K4)


def test_a_reference_unchanged_since_the_commit_passes(product):
    rule(product, git(product, "rev-parse", "HEAD"))
    commit_all(product)
    assert statuses(check(product), "CONF-K4") == {Status.PASS}


def test_a_reference_changed_after_the_entry_is_a_recommendation(product):
    rule(product, git(product, "rev-parse", "HEAD"))
    commit_all(product)
    (product / "src" / "loan.py").write_text("LIMIT = 6\n", encoding="utf-8")
    commit_all(product)
    [result] = [r for r in check(product) if r.check == "CONF-K4"]
    assert result.status is Status.RECOMMENDED
    assert result.where == f"{KB}/loan-limit.md" and "src/loan.py" in result.message


def test_code_and_entry_changed_in_the_same_commit_pass(product):
    """A squash merge puts both in one commit, after the commit the entry names."""
    base = git(product, "rev-parse", "HEAD")
    (product / "src" / "loan.py").write_text("LIMIT = 6\n", encoding="utf-8")
    rule(product, base)
    commit_all(product)
    assert statuses(check(product), "CONF-K4") == {Status.PASS}


def test_a_commit_that_is_not_there_is_not_run(product):
    rule(product, UNKNOWN_COMMIT)
    commit_all(product)
    assert statuses(check(product), "CONF-K4") == {Status.NOT_RUN}


def test_a_shallow_clone_is_not_run(product, tmp_path):
    rule(product, git(product, "rev-parse", "HEAD"))
    commit_all(product)
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "-q", "--depth", "1", product.as_uri(), str(clone))
    [result] = [r for r in check(clone) if r.check == "CONF-K4"]
    assert result.status is Status.NOT_RUN and "history" in result.message


def test_a_folder_outside_git_is_not_run(product):
    rule(product, UNKNOWN_COMMIT)
    shutil.rmtree(product / ".git", ignore_errors=True)
    assert failing(check(product)) == []
    assert statuses(check(product), "CONF-K4") == {Status.NOT_RUN}


def test_a_base_in_a_subfolder_of_the_repository(product):
    """A product inside a larger repository: paths are relative to the given root."""
    app = product / "apps" / "library"
    (app / "src").mkdir(parents=True)
    (app / "src" / "loan.py").write_text("LIMIT = 5\n", encoding="utf-8")
    base = commit_all(product)
    rule(app, base)
    commit_all(product)
    assert statuses(check(app), "CONF-K4") == {Status.PASS}
    (app / "src" / "loan.py").write_text("LIMIT = 6\n", encoding="utf-8")
    commit_all(product)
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
