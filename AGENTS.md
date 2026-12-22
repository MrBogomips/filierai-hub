# filierai-hub

The shared source of the FilierAI suite: the interface contract of the domain plugins, the common principles, the
taxonomy, the schema of the `filierai.yml` declaration file, the scenario cards and the conformance checks that a
plugin runs in its own CI. This repository is not a plugin and is never installed: plugins carry generated copies of
what they need at run time.

## Layout

| Path | Role |
|------|------|
| `spec/contract.md` | interface contract (normative) |
| `spec/principles.md` | common principles; the part between the `portable` markers is what plugins copy |
| `spec/efficiency-patterns.md` | efficiency patterns `EFF-n` that apply principle 18; versioned with the contract |
| `spec/taxonomy/` | taxonomy: one file per node, plus `README.md` with the rules and generated tables |
| `spec/schemas/` | JSON Schemas: declaration file, list of checks, trace event, domain knowledge base entry, taxonomy node, scenario card |
| `spec/examples/` | synthetic examples of the formats, checked by the tests |
| `spec/scenarios/` | scenario cards, one file per scenario |
| `spec/compatibility.md` | which plugin version follows which contract version |
| `src/filierai_hub/` | the `filierai-hub` command: checks and generators |
| `action.yml` | reusable GitHub Action that runs the checks in a plugin's CI |
| `tests/` | tests and fixture plugins |
| `VERSION` | the hub version, written into every generated copy |

`spec/` holds the sources of truth. Generated content (the tables in `spec/taxonomy/README.md`, the copies in
plugins) is never edited by hand: regenerate it.

## Public repository rules

- Everything is written in English.
- No client names, local paths, personal data or working notes. Examples are synthetic.
- No attribution to AI tools or models in commits, pull requests, issues, comments or documents: no co-author lines,
  no "generated with" lines, no session links.
- Before every push, run the test suite: it includes a scan for leaked identifiers, paths and attribution lines.

## Changes and versions

- The contract, the principles and the taxonomy each have their own version, written as `MAJOR.MINOR` in
  declarations. The hub has a semver version in `VERSION` and a matching `vX.Y.Z` tag.
- In 0.x every minor version of the contract may be incompatible. From 1.0 semver applies.
- Every change to the principles, the contract or the taxonomy is a pull request that states the decision behind it
  and lists the plugins it affects. The maintainer of the suite approves it. The compatibility table is updated in
  the same pull request.
- Taxonomy node identifiers are never reused. A retired node keeps its file with `status: retired` and names its
  replacement in `replaced_by`.
- Unknown fields in any file are preserved and ignored.

## Development

```sh
uv venv && uv pip install -e '.[test]'
.venv/bin/pytest
.venv/bin/filierai-hub selfcheck
```

`selfcheck` verifies that generated tables match their sources and that every node and scenario card is valid.

## Git / PR Working Policy

- Worktree usage: enabled
- Worktree location: integrated (`.claude/worktrees/`, excluded locally)
- Base branch: main
- Branch names: `feature/<slug>`, `fix/<slug>`
- Commit messages: conventional commits
- Recorded on: 2026-12-07
