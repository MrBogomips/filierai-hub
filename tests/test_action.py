"""The reusable action is not run by the tests: check that it parses and that its inputs and modes agree."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

ACTION = Path(__file__).resolve().parents[1] / "action.yml"


def test_action_is_valid_and_uses_only_declared_inputs():
    text = ACTION.read_text(encoding="utf-8")
    action = yaml.safe_load(text)
    declared = set(action["inputs"])
    assert declared == {"mode", "root", "taxonomy-path", "traces-path", "domain-kb-path", "python-version"}
    assert set(re.findall(r"inputs\.([a-z-]+)", text)) == declared
    for step in action["runs"]["steps"]:
        assert isinstance(step.get("with", {}), dict)


def test_action_runs_every_documented_mode():
    run = yaml.safe_load(ACTION.read_text(encoding="utf-8"))["runs"]["steps"][-1]["run"]
    for mode in ("plugin", "taxonomy-copy", "traces", "domain-kb"):
        assert re.search(rf"^\s+{mode}\)$", run, re.MULTILINE), mode
