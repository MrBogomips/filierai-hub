# filierai-hub

Shared principles, interface contract, taxonomy and conformance checks for the FilierAI suite of Claude Code
plugins.

The suite has domain plugins (engineering, user interface, security, operations) and a coordinating plugin that
consumes their outputs. The domain plugins do not know their consumer, but they share principles, an interface
contract and a taxonomy. This repository is the single source of those shared parts. It is not a plugin and is never
installed: each plugin carries generated copies of what it needs and checks them in its own CI.

## Contents

| Part | Where | Version |
|------|-------|---------|
| Interface contract of the domain plugins | [`spec/contract.md`](spec/contract.md) | 0.4 |
| Common principles | [`spec/principles.md`](spec/principles.md) | 0.5 |
| Efficiency patterns for verifications | [`spec/efficiency-patterns.md`](spec/efficiency-patterns.md) | contract 0.4 |
| Taxonomy, first two levels | [`spec/taxonomy/`](spec/taxonomy/README.md) | 0.6 |
| Schema of the `filierai.yml` declaration file | [`spec/schemas/filierai.schema.json`](spec/schemas/filierai.schema.json) | contract 0.4 |
| Schema of a skill's list of executable checks | [`spec/schemas/checks-list.schema.json`](spec/schemas/checks-list.schema.json) | contract 0.4 |
| Schema of an execution trace event | [`spec/schemas/trace-event.schema.json`](spec/schemas/trace-event.schema.json) | contract 0.4 |
| Reference scenario cards | [`spec/scenarios/`](spec/scenarios/) | — |
| Compatibility table | [`spec/compatibility.md`](spec/compatibility.md) | — |
| Conformance checks and generators | [`src/filierai_hub/`](src/filierai_hub/), [`action.yml`](action.yml) | hub release |

## Checking a domain plugin

A domain plugin keeps at its root:

- `filierai.yml`, its declaration (contract capability C8);
- `PRINCIPLES.md`, the generated copy of the principles.

Each skill keeps, under `skills/<skill>/references/`, what its declared capabilities require: the rule catalog
`rules.md` (C2), the pattern cards and their index `patterns/README.md` (C3), the list of checks `checks.md` (C7). A
part that is not there yet is declared in `known_deviations`. A skill that writes execution traces declares C9.

```yaml
# filierai.yml
contract: "0.4"
principles: "0.5"
taxonomy: "0.6"
skills:
  data-modeling:
    capabilities: [C1, C2, C3, C4, C5, C6, C7]
    rule_prefixes: [DM-S, DM-T]
    nodes: [domain.contexts, tactical.aggregates, persistence.data-access]
  writing-guide:
    capabilities: [C1]
    nodes: []
decisions_register: data-modeling
```

Generate the principles copy from the hub release you pin, and commit it:

```sh
pipx run --spec git+https://github.com/MrBogomips/filierai-hub@v0.3.0 \
  filierai-hub generate principles --out PRINCIPLES.md
```

Run the checks in GitHub Actions:

```yaml
- uses: actions/checkout@v4
- uses: MrBogomips/filierai-hub@v0.3.0
  # with:
  #   root: .   # plugin root, relative to the workspace (default)
```

On any other CI:

```sh
pipx run --spec git+https://github.com/MrBogomips/filierai-hub@v0.3.0 \
  filierai-hub check plugin --root .
```

Add `--format yaml` for the machine-readable findings block of the contract's report format.

## Checking a copy of the taxonomy

A consumer of the taxonomy carries a generated copy: a folder with `index.yml` and one file per node.

```sh
filierai-hub generate taxonomy --out <folder>
filierai-hub check taxonomy-copy --root . --path <folder>
```

```yaml
- uses: MrBogomips/filierai-hub@v0.3.0
  with:
    mode: taxonomy-copy
    taxonomy-path: <folder>
```

## Checking execution traces

A skill that declares C9 writes one event per run to `<plugin>.jsonl`, in the folder named by `HARNESS_TRACE_DIR`,
and writes nothing when the variable is unset (contract, section 11). To check the events, run a script of the
plugin with the variable set, then:

```sh
HARNESS_TRACE_DIR="$PWD/traces" python3 skills/data-modeling/scripts/check_model.py
filierai-hub check traces --root . --path traces
```

```yaml
- uses: MrBogomips/filierai-hub@v0.3.0
  with:
    mode: traces
    traces-path: traces
```

## The checks

| Check | What it verifies |
|-------|------------------|
| `CONF-D1` | `filierai.yml` exists and matches the schema |
| `CONF-D2`–`D4` | declared contract, principles and taxonomy versions are the ones this hub release carries |
| `CONF-D5` | every declared node is an active node of the taxonomy; a retired node fails, with its replacement |
| `CONF-D6` | every declared skill has `skills/<name>/SKILL.md` |
| `CONF-D7` | every skill declares C1 |
| `CONF-D8` | a skill declares C2 if and only if it lists rule prefixes |
| `CONF-D9` | rule prefixes are unique across skills |
| `CONF-D10` | every entry of `known_deviations` names a declared skill and a capability that skill declares |
| `CONF-P1`, `P2` | the principles copy exists and matches the source |
| `CONF-S1`, `S2` | works on its own: no dependency on the consumer in the plugin manifest, and no file names the consumer (the hub's name and `filierai.yml` excepted) |
| `CONF-C2` | the skill's rule catalog exists and has at least one rule for each declared prefix |
| `CONF-C3` | the skill's pattern index exists, with at least one card, and links every card |
| `CONF-C7` | the skill's list of checks exists, matches its schema and has unique identifiers |
| `CONF-C9` | a skill that declares C9 belongs to a plugin with a code file that names `HARNESS_TRACE_DIR` (documentation does not count); the events are then reported as not run, because they are written at run time. When no skill declares C9 the check reports a recommendation (`ADVICE`), which does not fail |
| `CONF-C1`, `C4`–`C6` | reported as not run: tailoring lives in the user's project, and the contract fixes no location for the survey, reviewer and decisions formats |
| `CONF-V1` | `check traces`: every line of a trace file is one event that matches the schema and names the plugin of the file |
| `CONF-T1`, `T2` | a taxonomy copy declares this hub's taxonomy version and matches its nodes |

A copy is compared without the line that carries the hub version, so a new hub release that leaves the principles or
the taxonomy unchanged does not break existing copies.

A capability check that fails on a skill and capability listed in `known_deviations` is reported as a known
deviation (`KNOWN`), with the declared reason, and does not fail the run. The YAML output lists it under
`known_deviations`.

A recommendation (`ADVICE`) reports something the contract strongly recommends and the plugin does not have. It
does not fail the run. The YAML output lists it under `recommendations`.

No check verifies principle 18 (every verification is proportionate to the change it checks): a reviewer does, with
the [efficiency patterns](spec/efficiency-patterns.md) as the criterion.

Exit status: 0 when no check fails (checks not run, known deviations and recommendations do not fail), 1 when a
check fails, 2 on a usage error.

## Versions

The hub release is in [`VERSION`](VERSION) and in the `vX.Y.Z` tag. The contract, the principles and the taxonomy
have their own versions, listed in [`spec/versions.yml`](spec/versions.yml). In 0.x every minor version of the
contract may be incompatible.

## License

MIT.
