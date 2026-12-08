from __future__ import annotations

from collections import Counter
from pathlib import Path

import pytest
import yaml

from conftest import failing, statuses
from filierai_hub import taxonomy
from filierai_hub.data import versions
from filierai_hub.frontmatter import Document
from filierai_hub.report import Status


@pytest.fixture(scope="module")
def nodes():
    return [d.header for d in taxonomy.load_nodes()]


def second_level(nodes):
    return [n for n in nodes if n["level"] == 2]


def test_source_is_valid():
    assert taxonomy.validate_source() == []


def test_counts(nodes):
    l2 = second_level(nodes)
    assert sum(n["level"] == 1 for n in nodes) == 10
    assert len(l2) == 69
    assert Counter(n["type"] for n in l2) == {"ABB": 55, "SBB": 14}
    assert sum(n["structural"] for n in l2) == 24
    assert Counter(n["plugin"] for n in l2) == {"eng-skills": 42, "ops-skills": 15, "sec-skills": 6, "ui-skills": 6}
    assert sum(n["planned"] for n in l2) == 30


def test_scope_follows_branch(nodes):
    expected = {
        "architecture": "architecture", "domain": "architecture", "code": "backend", "tactical": "backend",
        "integration": "integration", "testing": "integration", "frontend": "frontend",
        "platform": "platform", "operations": "platform", "security": "security",
    }
    for n in nodes:
        branch = n["id"].split(".")[0]
        assert n["scope"] == expected[branch], n["id"]


def test_skip_conditions(nodes):
    by_id = {n["id"]: n for n in nodes}
    assert by_id["tactical.aggregates"]["skip_if"] == ["domain.approach != ddd"]
    assert by_id["tactical.persistence"]["skip_if"] == []
    assert by_id["tactical.orm"]["skip_if"] == []
    assert by_id["frontend.kit"]["skip_if"] == ["frontend == none"]


def test_generate_and_check_copy(tmp_path: Path):
    taxonomy.write_copy(tmp_path / "taxonomy")
    index = yaml.safe_load((tmp_path / "taxonomy" / "index.yml").read_text())
    assert index["generated_from"] == {"hub": versions().hub, "taxonomy": versions().taxonomy}
    assert len(index["nodes"]) == 79
    assert failing(taxonomy.check_copy(tmp_path, "taxonomy")) == []


def test_regenerating_replaces_listed_nodes_and_keeps_other_files(tmp_path: Path):
    out = tmp_path / "taxonomy"
    taxonomy.write_copy(out)
    (out / "code.solid.md").write_text("edited\n")
    (out / "notes.txt").write_text("mine\n")
    taxonomy.write_copy(out)
    assert (out / "notes.txt").read_text() == "mine\n"
    [extra] = failing(taxonomy.check_copy(tmp_path, "taxonomy"))
    assert extra.where == "taxonomy/notes.txt"


def test_regenerating_deletes_only_source_nodes_listed_in_the_index(tmp_path: Path):
    out = tmp_path / "taxonomy"
    taxonomy.write_copy(out)
    (out / "my-notes.md").write_text("mine\n")
    (tmp_path / "outside.md").write_text("mine\n")
    index = out / "index.yml"
    index.write_text(index.read_text() + "- my-notes\n- ../outside\n- ..\\outside\n")
    taxonomy.write_copy(out)
    assert (out / "my-notes.md").exists()
    assert (tmp_path / "outside.md").exists()


def test_tampered_index_fails(tmp_path: Path):
    taxonomy.write_copy(tmp_path / "t")
    index = tmp_path / "t" / "index.yml"
    data = yaml.safe_load(index.read_text())
    data["nodes"] = ["bogus"]
    index.write_text(yaml.safe_dump(data))
    assert statuses(taxonomy.check_copy(tmp_path, "t"), "CONF-T1") == {Status.FAIL}


def test_extra_file_of_any_type_fails(tmp_path: Path):
    taxonomy.write_copy(tmp_path / "t")
    (tmp_path / "t" / "extra.txt").write_text("x\n")
    [result] = failing(taxonomy.check_copy(tmp_path, "t"))
    assert result.where == "t/extra.txt"


def test_generate_refuses_a_foreign_folder(tmp_path: Path):
    (tmp_path / "notes.md").write_text("mine\n")
    with pytest.raises(ValueError):
        taxonomy.write_copy(tmp_path)
    assert (tmp_path / "notes.md").exists()


def test_generate_refuses_a_foreign_index(tmp_path: Path):
    (tmp_path / "index.yml").write_text("title: my docs\n")
    (tmp_path / "page.md").write_text("mine\n")
    with pytest.raises(ValueError):
        taxonomy.write_copy(tmp_path)
    assert (tmp_path / "page.md").exists() and (tmp_path / "index.yml").exists()


def test_edited_node_fails(tmp_path: Path):
    taxonomy.write_copy(tmp_path / "t")
    node = tmp_path / "t" / "domain.approach.md"
    node.write_text(node.read_text().replace("CRUD", "Active Record"))
    [result] = failing(taxonomy.check_copy(tmp_path, "t"))
    assert result.check == "CONF-T2" and result.where.startswith("t/domain.approach.md:")


def test_missing_and_extra_nodes_fail(tmp_path: Path):
    taxonomy.write_copy(tmp_path / "t")
    (tmp_path / "t" / "code.solid.md").unlink()
    (tmp_path / "t" / "code.extra.md").write_text("x\n")
    wheres = {r.where for r in failing(taxonomy.check_copy(tmp_path, "t"))}
    assert wheres == {"t/code.solid.md", "t/code.extra.md"}


def test_other_taxonomy_version_fails(tmp_path: Path):
    taxonomy.write_copy(tmp_path / "t")
    index = tmp_path / "t" / "index.yml"
    index.write_text(index.read_text().replace(f"taxonomy: '{versions().taxonomy}'", "taxonomy: '0.3'"))
    assert statuses(taxonomy.check_copy(tmp_path, "t"), "CONF-T1") == {Status.FAIL}


def test_other_hub_version_passes(tmp_path: Path):
    taxonomy.write_copy(tmp_path / "t")
    index = tmp_path / "t" / "index.yml"
    index.write_text(index.read_text().replace(f"hub: {versions().hub}", "hub: 0.0.9"))
    assert failing(taxonomy.check_copy(tmp_path, "t")) == []


def test_missing_copy_folder_fails(tmp_path: Path):
    assert statuses(taxonomy.check_copy(tmp_path, "nowhere"), "CONF-T1") == {Status.FAIL}


def _doc(node_id: str, **fields) -> Document:
    return Document(Path(f"{node_id}.md"), {"id": node_id, "options": [], "recommended": None, "skip_if": [],
                                            **fields}, "")


def test_recommended_must_be_an_option():
    errors = taxonomy.option_errors([_doc("a.b", options=["x", "y"], recommended="z")])
    assert errors == ["a.b.md: recommended 'z' is not one of the options"]


def test_skip_condition_must_use_an_option_of_the_node_it_reads():
    docs = [_doc("a.b", options=["ddd", "crud"]), _doc("a.c", skip_if=["a.b != dd"])]
    assert taxonomy.option_errors(docs) == ["a.c.md: skip_if compares a.b with 'dd', which is not one of its options"]


def test_skip_condition_on_a_node_without_options_is_free():
    docs = [_doc("a"), _doc("a.c", skip_if=["a == none"])]
    assert taxonomy.option_errors(docs) == []


def test_structural_nodes_and_categories(nodes):
    for n in nodes:
        if n["structural_category"] is not None:
            assert n["structural"], n["id"]


PROPOSAL = Path(__file__).parents[1] / "proposals" / "structural-categories.md"


@pytest.mark.skipif(not PROPOSAL.is_file(), reason="no category proposal under review")
def test_proposal_lists_every_node_with_its_current_options(nodes):
    rows = {}
    for line in PROPOSAL.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if line.startswith("| `") and len(cells) == 4 and "." in cells[0]:
            rows[cells[0].strip("`")] = [] if cells[3] == "open" else [o.strip(" `") for o in cells[3].split(",")]
    assert rows == {n["id"]: n["options"] for n in second_level(nodes)}
