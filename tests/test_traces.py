from __future__ import annotations

import json
from pathlib import Path

from conftest import failing, statuses
from filierai_hub import traces
from filierai_hub.cli import main
from filierai_hub.report import Status

EVENT = {
    "plugin": "sample-skills",
    "version": "1.2.0",
    "skill": "data-modeling",
    "script": "skills/data-modeling/scripts/check_model.py",
    "start": "2026-12-10T09:30:00Z",
    "duration_ms": 1840,
    "outcome": "ok",
    "phases": [{"name": "read", "duration_ms": 300}, {"name": "compare", "duration_ms": 1540, "outcome": "ok"}],
}


def write(folder: Path, *events, name: str = "sample-skills.jsonl") -> Path:
    folder.mkdir(exist_ok=True)
    lines = [e if isinstance(e, str) else json.dumps(e) for e in events]
    # bytes, not text: on Windows a text write would turn every line feed into CRLF
    (folder / name).write_bytes("".join(line + "\n" for line in lines).encode("utf-8"))
    return folder


def check(tmp_path: Path, *events, **kwargs):
    write(tmp_path / "traces", *events, **kwargs)
    return traces.check(tmp_path, "traces")


def test_valid_events_pass(tmp_path):
    results = check(tmp_path, EVENT, {**EVENT, "outcome": "not_run", "x-extra": 1})
    assert failing(results) == [] and statuses(results, "CONF-V1") == {Status.PASS}


def test_an_event_needs_a_skill_or_a_script(tmp_path):
    only_script = {k: v for k, v in EVENT.items() if k != "skill"}
    neither = {k: v for k, v in only_script.items() if k != "script"}
    assert failing(check(tmp_path, only_script)) == []
    [result] = failing(check(tmp_path, EVENT, neither))
    assert result.where == "traces/sample-skills.jsonl:2"


def test_bad_values_fail_with_the_line(tmp_path):
    bad = [{**EVENT, "outcome": "passed"}, {**EVENT, "start": "2026-12-10 09:30"}, {**EVENT, "duration_ms": -1},
           {**EVENT, "duration_ms": 1.5}, "not json", "[1, 2]"]
    results = failing(check(tmp_path, *bad))
    assert [r.where for r in results] == [f"traces/sample-skills.jsonl:{n}" for n in range(1, 7)]


def test_plugin_must_match_the_file_name(tmp_path):
    [result] = failing(check(tmp_path, {**EVENT, "plugin": "other-skills"}))
    assert "sample-skills" in result.message


def test_a_single_file_can_be_checked(tmp_path):
    write(tmp_path / "traces", EVENT)
    assert failing(traces.check(tmp_path, "traces/sample-skills.jsonl")) == []


def test_missing_path_fails_and_empty_folder_is_not_run(tmp_path):
    assert statuses(traces.check(tmp_path, "nowhere"), "CONF-V1") == {Status.FAIL}
    (tmp_path / "traces").mkdir()
    assert statuses(traces.check(tmp_path, "traces"), "CONF-V1") == {Status.NOT_RUN}


def test_blank_lines_and_crlf_are_not_allowed(tmp_path):
    folder = tmp_path / "traces"
    folder.mkdir()
    (folder / "sample-skills.jsonl").write_bytes((json.dumps(EVENT) + "\r\n\n").encode())
    assert len(failing(traces.check(tmp_path, "traces"))) == 2


def test_phase_names_are_free_text(tmp_path):
    event = {**EVENT, "phases": [{"name": "Read files", "duration_ms": 3}]}
    assert failing(check(tmp_path, event)) == []
    [result] = failing(check(tmp_path, {**EVENT, "phases": [{"name": "", "duration_ms": 3}]}))
    assert result.check == "CONF-V1"


def test_script_path_is_relative_with_forward_slashes(tmp_path):
    bad = [{**EVENT, "script": "skills\\adr\\x.py"}, {**EVENT, "script": "/abs/x.py"}]
    assert len(failing(check(tmp_path, *bad))) == 2


def test_missing_final_line_feed_and_non_utf8_fail(tmp_path):
    folder = tmp_path / "traces"
    folder.mkdir()
    (folder / "sample-skills.jsonl").write_bytes(json.dumps(EVENT).encode())
    [result] = failing(traces.check(tmp_path, "traces"))
    assert "line feed" in result.message
    (folder / "sample-skills.jsonl").write_bytes(b"\xff\xfe\x00")
    [result] = failing(traces.check(tmp_path, "traces"))
    assert "UTF-8" in result.message


def test_cli_check_traces(tmp_path, capsys):
    write(tmp_path / "traces", EVENT)
    assert main(["check", "traces", "--root", str(tmp_path), "--path", "traces"]) == 0
    write(tmp_path / "traces", {**EVENT, "outcome": "passed"})
    assert main(["check", "traces", "--root", str(tmp_path), "--path", "traces"]) == 1
