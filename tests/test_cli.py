from __future__ import annotations

import shutil

import pytest
import yaml

from filierai_hub.cli import main
from filierai_hub.data import versions


def test_version(capsys):
    assert main(["version"]) == 0
    v = versions()
    assert capsys.readouterr().out.strip() == (
        f"hub {v.hub}, contract {v.contract}, principles {v.principles}, taxonomy {v.taxonomy}"
    )


def test_selfcheck_passes(capsys):
    assert main(["selfcheck"]) == 0


def test_check_plugin_passes_with_unlocated_capabilities_not_run(plugin, capsys):
    root = plugin()
    assert main(["check", "plugin", "--root", str(root), "--format", "yaml"]) == 0
    block = yaml.safe_load(capsys.readouterr().out)
    assert block["findings"] == []
    assert block["not_run"] == ["CONF-C1", "CONF-C4", "CONF-C5", "CONF-C6"]
    assert block["known_deviations"] == []
    assert [r["rule"] for r in block["recommendations"]] == ["CONF-C9"]


def test_a_recommendation_is_shown_and_does_not_fail(plugin, capsys):
    assert main(["check", "plugin", "--root", str(plugin())]) == 0
    out = capsys.readouterr().out
    assert "ADVICE   CONF-C9" in out and "1 recommendations" in out


def test_principles_path_is_not_an_option(plugin):
    with pytest.raises(SystemExit) as exc:
        main(["check", "plugin", "--root", str(plugin()), "--principles-path", "docs/p.md"])
    assert exc.value.code == 2


def test_known_deviation_is_listed_and_does_not_fail(plugin, capsys):
    root = plugin()
    shutil.rmtree(root / "skills" / "data-modeling" / "references" / "patterns")
    decl = root / "filierai.yml"
    decl.write_text(decl.read_text(encoding="utf-8") + (
        "known_deviations:\n  - skill: data-modeling\n    capability: C3\n"
        "    reason: cards not written yet\n    closed_by: the next release\n"), encoding="utf-8")
    assert main(["check", "plugin", "--root", str(root), "--format", "yaml"]) == 0
    block = yaml.safe_load(capsys.readouterr().out)
    assert [d["rule"] for d in block["known_deviations"]] == ["CONF-C3"]


def test_check_plugin_fails_with_findings_block(plugin, capsys):
    root = plugin()
    (root / "PRINCIPLES.md").unlink()
    assert main(["check", "plugin", "--root", str(root), "--format", "yaml"]) == 1
    block = yaml.safe_load(capsys.readouterr().out)
    [finding] = block["findings"]
    assert finding["rule"] == "CONF-P1" and finding["source"] == "check" and finding["severity"] == "high"
    assert block["verdict"] == {"high": 1, "medium": 0, "low": 0}


def test_check_empty_plugin_passes(plugin):
    assert main(["check", "plugin", "--root", str(plugin("empty"))]) == 0


def test_taxonomy_copy_round_trip(tmp_path):
    assert main(["generate", "taxonomy", "--out", str(tmp_path / "tax")]) == 0
    assert main(["check", "taxonomy-copy", "--root", str(tmp_path), "--path", "tax"]) == 0


def test_generate_taxonomy_refuses_foreign_folder(tmp_path):
    (tmp_path / "keep.txt").write_text("x")
    assert main(["generate", "taxonomy", "--out", str(tmp_path)]) == 2


@pytest.mark.parametrize("bad", ["/abs/path", "../outside"])
def test_paths_must_stay_inside_root(plugin, bad):
    with pytest.raises(SystemExit) as exc:
        main(["check", "taxonomy-copy", "--root", str(plugin()), "--path", bad])
    assert exc.value.code == 2


def test_missing_root_is_a_usage_error(tmp_path):
    with pytest.raises(SystemExit) as exc:
        main(["check", "plugin", "--root", str(tmp_path / "missing")])
    assert exc.value.code == 2
