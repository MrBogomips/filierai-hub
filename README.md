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
| Interface contract of the domain plugins | [`spec/contract.md`](spec/contract.md) (from release 0.1.0) | 0.2 |
| Common principles | [`spec/principles.md`](spec/principles.md) | 0.2 |
| Taxonomy, first two levels | [`spec/taxonomy/`](spec/taxonomy/README.md) | 0.4 |
| Schema of the `filierai.yml` declaration file | [`spec/schemas/filierai.schema.json`](spec/schemas/filierai.schema.json) | contract 0.2 |
| Reference scenario cards | [`spec/scenarios/`](spec/scenarios/) | — |
| Compatibility table | [`spec/compatibility.md`](spec/compatibility.md) | — |
| Conformance checks and generators | [`src/filierai_hub/`](src/filierai_hub/), [`action.yml`](action.yml) | hub release |

## Checking a domain plugin

A domain plugin keeps at its root:

- `filierai.yml`, its declaration (contract capability C8);
- `PRINCIPLES.md`, the generated copy of the principles.

```yaml
# filierai.yml
contract: "0.2"
principles: "0.2"
taxonomy: "0.4"
skills:
  data-modeling:
    capabilities: [C1, C2, C3, C4, C5, C6, C7]
    rule_prefixes: [DM-S, DM-T]
    nodes: [domain.contexts, tactical.aggregates, tactical.persistence]
  writing-guide:
    capabilities: [C1]
    nodes: []
decisions_register: data-modeling
```

Generate the principles copy from the hub release you pin, and commit it:

```sh
pipx run --spec git+https://github.com/MrBogomips/filierai-hub@v0.1.0-rc.1 \
  filierai-hub generate principles --out PRINCIPLES.md
```

Run the checks in GitHub Actions:

```yaml
- uses: actions/checkout@v4
- uses: MrBogomips/filierai-hub@v0.1.0-rc.1
  # with:
  #   root: .                          # plugin root, relative to the workspace (default)
  #   principles-path: PRINCIPLES.md   # relative to root (default)
```

On any other CI:

```sh
pipx run --spec git+https://github.com/MrBogomips/filierai-hub@v0.1.0-rc.1 \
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
- uses: MrBogomips/filierai-hub@v0.1.0-rc.1
  with:
    mode: taxonomy-copy
    taxonomy-path: <folder>
```

## The checks

| Check | What it verifies |
|-------|------------------|
| `CONF-D1` | `filierai.yml` exists and matches the schema |
| `CONF-D2`–`D4` | declared contract, principles and taxonomy versions are the ones this hub release carries |
| `CONF-D5` | every declared node exists in the taxonomy |
| `CONF-D6` | every declared skill has `skills/<name>/SKILL.md` |
| `CONF-D7` | every skill declares C1 |
| `CONF-D8` | a skill declares C2 if and only if it lists rule prefixes |
| `CONF-D9` | rule prefixes are unique across skills |
| `CONF-P1`, `P2` | the principles copy exists and matches the source |
| `CONF-S1`, `S2` | works on its own: no dependency on the consumer in the plugin manifest, and no file names the consumer (the hub's name and `filierai.yml` excepted) |
| `CONF-C1`–`C7` | presence of what each declared capability requires: reported as not run, because contract 0.2 does not fix where those parts live in a plugin |
| `CONF-T1`, `T2` | a taxonomy copy declares this hub's taxonomy version and matches its nodes |

A copy is compared without the line that carries the hub version, so a new hub release that leaves the principles or
the taxonomy unchanged does not break existing copies.

Exit status: 0 when no check fails (checks not run do not fail), 1 when a check fails, 2 on a usage error.

## Versions

The hub release is in [`VERSION`](VERSION) and in the `vX.Y.Z` tag. The contract, the principles and the taxonomy
have their own versions, listed in [`spec/versions.yml`](spec/versions.yml). In 0.x every minor version of the
contract may be incompatible.

## License

MIT.
