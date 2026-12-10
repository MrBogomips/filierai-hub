"""Check execution traces against the contract's format (capability C9, principle 17).

A trace is a JSON Lines file, `<plugin>.jsonl`, in the folder the harness names in the
`HARNESS_TRACE_DIR` environment variable. The hub never runs a plugin: a plugin's CI runs a
script with the variable set and hands the folder to this check.
"""

from __future__ import annotations

import json
from pathlib import Path

from .frontmatter import schema_errors
from .report import Result, failed, not_run, passed

VARIABLE = "HARNESS_TRACE_DIR"
SUFFIX = ".jsonl"
EVENT_SCHEMA = "trace-event.schema.json"
CHECK = "CONF-V1"


def _line_errors(line: str, plugin: str) -> list[str]:
    if line.endswith("\r"):
        return ["the line ends with CRLF; the format asks for LF"]
    if not line.strip():
        return ["blank line; every line is one event"]
    try:
        event = json.loads(line)
    except json.JSONDecodeError as exc:
        return [f"not valid JSON: {exc.msg}"]
    if not isinstance(event, dict):
        return ["the event is not a JSON object"]
    errors = schema_errors(event, EVENT_SCHEMA)
    if isinstance(event.get("plugin"), str) and event["plugin"] != plugin:
        errors.append(f"plugin {event['plugin']!r} differs from the file name: this file holds the events of {plugin}")
    return errors


def _check_file(path: Path, where: str) -> tuple[int, list[Result]]:
    try:
        text = path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return 0, [failed(CHECK, "the trace is not UTF-8 text", where)]
    lines = text.split("\n")
    results: list[Result] = []
    if lines[-1] != "":
        results.append(failed(CHECK, "the last event does not end with a line feed", f"{where}:{len(lines)}"))
    else:
        lines.pop()
    for number, line in enumerate(lines, start=1):
        results += [failed(CHECK, error, f"{where}:{number}") for error in _line_errors(line, path.stem)]
    return len(lines), results


def check(root: Path, trace_path: str) -> list[Result]:
    """Check one trace file, or every `*.jsonl` file of a folder."""
    target = root / trace_path
    if target.is_file():
        files = [target]
    elif target.is_dir():
        files = sorted(p for p in target.iterdir() if p.is_file() and p.name.endswith(SUFFIX))
        if not files:
            return [not_run(CHECK, f"no {SUFFIX} file in {trace_path}: no trace to check")]
    else:
        return [failed(CHECK, "trace file or folder not found", trace_path)]
    results: list[Result] = []
    events = 0
    for path in files:
        count, file_results = _check_file(path, path.relative_to(root).as_posix())
        events += count
        results += file_results
    return results or [passed(CHECK, f"{events} events in {len(files)} trace files match the format")]
