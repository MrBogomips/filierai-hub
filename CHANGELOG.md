# Changelog

## 0.4.1

The taxonomy now matches the skills the plugins have released. Contract 0.5, principles 0.5 and taxonomy 0.7 keep
their versions.

- A plugin pinned to 0.4.0 has nothing to do. Moving its pin changes no declaration; regenerating `PRINCIPLES.md`
  changes only its hub version.
- A consumer that moves its pin regenerates its taxonomy copy: the front matter of 40 nodes changed, and a copy
  generated from 0.4.0 fails `CONF-T2` against this release.

Taxonomy 0.7:

- `planned` is false for the 40 nodes that were waiting for a skill: each is now declared by the plugin and the skill
  the node names. No planned node is left.
- `architecture.evolution` is structural, in the category `public-contracts`: changing or removing something that
  others use touches a public contract. 25 nodes are structural, 5 of them in `public-contracts`.
- No node is added or retired, and no question, option, skip condition, plugin or skill changes. The version stays
  0.7 because a declaration names the taxonomy version exactly and nothing a declaration refers to has changed.

Compatibility table: rows for eng-skills 0.15.0, ui-skills 0.3.0, sec-skills 0.3.1, ops-skills 0.4.0 and filierai
0.5.1. They were released outside an integration gate, so their Gate column is empty (`—`).

## 0.4.0

Contract 0.5 and taxonomy 0.7. Principles stay at 0.5. A plugin moving to this release:

1. declares `contract: "0.5"` and `taxonomy: "0.7"`; its `PRINCIPLES.md` stays valid;
2. lists the new nodes for the skills that carry them, once those skills exist;
3. where it can, shortens the descriptions of skills and agents to 600 characters.

A plugin on contract 0.4 stays pinned to 0.3.x and keeps passing. A consumer regenerates its taxonomy copy.

Contract 0.5:

- C10, domain knowledge base (new, optional): Markdown files in the product's repository, `docs/domain/` by default,
  one per entry. An entry has a type (`concept`, `rule`, `process`, `actor`, `business-choice`), its file name as
  the identifier, Markdown links to other entries and optional code references. The schema is
  `spec/schemas/domain-entry.schema.json`; `spec/examples/domain-kb/` is an example.
- Section 15: the description of a skill or an agent has at most 600 characters. Recommended, not mandatory.
- "Contract versions" is now section 16.

Taxonomy 0.7:

- Four new nodes, all with a planned skill:

  | Node | Plugin | Skill |
  |------|--------|-------|
  | `architecture.evolution` | eng-skills | `safe-migration` |
  | `platform.rollout` | ops-skills | `release-rollout` |
  | `security.threat-model` | sec-skills | `threat-modeling` |
  | `operations.incidents` | ops-skills | `incident-readiness` |

- Every second-level node names its skill. `operations.performance` moves from `observability` to
  `performance-engineering`.
- `planned` is realigned with the skills that exist: false for the nodes of `api-design`, `delivery` and
  `supply-chain`, now released; true for the nodes assigned to a skill still to come, which had no skill before.
- 73 second-level nodes, 40 of them planned. No node is retired, and no question, option or structural category
  changes.

Checks:

- New command `filierai-hub check domain-kb` and action mode `domain-kb`, with the input `domain-kb-path`
  (`CONF-K1`–`K4`).
- `CONF-A1`: a description over 600 characters is a recommendation.
- `CONF-D11`: at most one skill declares C10.
- `CONF-D1` and `CONF-P1` fail when `filierai.yml` or `PRINCIPLES.md` is a link to a file outside the plugin, which an
  installation does not carry.
- Recommendations in the YAML output have a `where` field.
- Several plugins in one repository: the command and the action are tested with `root` in a subfolder.

## 0.3.1

Scenario cards and the compatibility rows of the second integration gate. Contract 0.4, principles 0.5 and taxonomy
0.6 are unchanged: a plugin pinned to 0.3.0 has nothing to do, and moving its pin regenerates only the hub version in
its principles copy.

- New scenario cards, all `planned`: V2, internal help desk (.NET in Transaction Script by vertical slice, with a React
  and TypeScript single-page application in the same repository); V3, library lending (modular monolith in Java with
  Spring Boot and Spring Modulith); V6, purchase requests with approvals (an enterprise brownfield in Java with Spring
  Boot, written without FilierAI).
- There is no V4 card: that number belonged to a case withdrawn before it had one, and it is not reused.
- Scenario card schema: new optional field `stack`, the languages and frameworks of the reference project. V1 now
  declares it. Cards without it stay valid.
- Compatibility table: rows of gate I2, with filierai 0.2.0, eng-skills 0.12.0, and ui-skills, sec-skills and
  ops-skills 0.2.0, on contract 0.4, principles 0.5 and taxonomy 0.6.

## 0.3.0

Contract 0.4, principles 0.5 and taxonomy 0.6. A plugin moving to this release:

1. declares `contract: "0.4"`, `principles: "0.5"` and `taxonomy: "0.6"`, and regenerates its `PRINCIPLES.md`;
2. replaces the retired taxonomy nodes in its declaration (table below);
3. moves the values its scripts read from each tailoring file into the file's YAML front matter;
4. where it can, writes execution traces and declares C9 for the skills that do.

A consumer regenerates its taxonomy copy, stops asking the retired nodes and moves the answers already recorded for
them.

Principles 0.5:

- New section "Visibility and efficiency", with two principles. Principles 1 to 16 are unchanged.
- Principle 17: the plugin shows how it works. Where the harness names a place for traces, the plugin records the
  runs of its skills and scripts there; without that place it writes nothing. Strongly recommended, not mandatory.
- Principle 18: every verification is proportionate to the change it checks. Mandatory for the skills that plan or
  run tests, CI, checks and scripts; a reviewer verifies it.
- Principles 0.4 was never released by this hub: the copy goes from 0.3 to 0.5.

Contract 0.4:

- C1, tailoring: one form only. The values a script reads are the keys of the tailoring file's YAML front matter; a
  block of keys and values in the body is no longer a tailoring format. A skill that finds its file in an earlier
  form rewrites it, keeping every value.
- C9, execution traces (new, optional, strongly recommended): the folder is named by the environment variable
  `HARNESS_TRACE_DIR`; the plugin appends one JSON object per run to `<plugin>.jsonl`, with `plugin`, `version`,
  `skill` or `script`, `start`, `duration_ms`, `outcome` and optional `phases`. The schema is
  `spec/schemas/trace-event.schema.json`. With the variable unset the plugin writes nothing.
- Section 12 (was 11), taxonomy nodes: a retired node keeps its file with `status: retired`, and `replaced_by` names
  its replacement.
- Section 13, proportionate verification: what principle 18 asks of a skill.
- New document, [efficiency patterns](spec/efficiency-patterns.md): the six patterns `EFF-1` to `EFF-6` that apply
  principle 18. A plugin's rules cite the patterns they realize by identifier.

Taxonomy 0.6:

- New first-level branch `persistence`, the fifth, with four nodes moved out of `tactical`. None of them has a skip
  condition: a project stores data whatever its domain approach.

  | Retired node | Replaced by |
  |--------------|-------------|
  | `tactical.persistence` | `persistence.data-access` |
  | `tactical.concurrency` | `persistence.concurrency` |
  | `tactical.orm` | `persistence.orm` |
  | `tactical.database` | `persistence.database` |

  Question, options and structural category are unchanged, so a recorded answer moves as it is.
  `tactical.concurrency` and `tactical.database` were skipped when `domain.approach` was not DDD: such a project has
  no answer to move, and answers the two new nodes as new questions.
- `tactical` now holds the five domain-driven design nodes, `tactical.read-side` included, all skipped when
  `domain.approach` is not DDD.
- `operations.observability-stack` has a fourth option, `none`: a project without observability products closes the
  node with a declared choice.
- Eleven branches, one more than before, and 69 active second-level nodes, as before; the four retired nodes stay in the source and in the
  generated copy, and are left out of the tables and counts.

Checks:

- `CONF-D5` fails on a retired node and names its replacement.
- `CONF-C9`: a skill that declares C9 fails when no code file of the plugin names `HARNESS_TRACE_DIR`; otherwise the
  events are reported as not run, because they are written at run time. When a plugin has skills and none declares
  C9, the check reports a recommendation.
- New outcome, recommendation (`ADVICE` in the text output, `recommendations` in the YAML output): something the
  contract strongly recommends and the plugin lacks. It does not fail the run.
- New command `filierai-hub check traces --path <file or folder>` and action mode `traces` (`CONF-V1`): every line
  of a trace file is one event that matches the schema and names the plugin of the file.
- The self-check verifies that a retired node is replaced by an active one and that no active node has a retired
  parent or skip condition.

Compatibility table: the rows of the first integration gate, for the plugin releases that follow contract 0.3.

## 0.2.0

Contract 0.3, principles 0.3 and taxonomy 0.5. A plugin moving to this release declares `contract: "0.3"`,
`principles: "0.3"` and `taxonomy: "0.5"` and regenerates its `PRINCIPLES.md`; a consumer regenerates its taxonomy
copy.

Principles 0.3:

- New section "On the shoulders of the model", with principle 16: the plugin steers the model and does not teach it
  what it can already do. Content enters a plugin only if it fixes a choice, makes the outputs repeatable and
  comparable, or fills an observed and documented gap in the model. Principles 1 to 15 are unchanged. No automatic
  check verifies principle 16: a reviewer applies its criterion.

Contract 0.3:

- Fixed locations, relative to the plugin root:
  - rule catalog (C2): `skills/<skill>/references/rules.md`;
  - pattern cards and their index (C3): `skills/<skill>/references/patterns/<pattern>.md` and `README.md`;
  - list of executable checks (C7): `skills/<skill>/references/checks.md`, with a front matter of its own schema;
  - principles copy (C8): `PRINCIPLES.md`.
- `known_deviations` in `filierai.yml`: a declared capability a skill does not meet in full yet, with the reason and
  the change that will close it.
- Section 11, taxonomy nodes: the closed list of five structural categories, and the form of `options` and
  `recommended`.

Taxonomy 0.5:

- `options` proposed for every second-level node; 14 nodes have an open answer and no options. `recommended` stays
  empty.
- Structural categories assigned: the 24 structural nodes have one (6 `transaction-boundaries`, 6
  `consistency-ordering`, 4 `public-contracts`, 2 `data-schema`, 6 `security-authorization`); the other 45 are not
  structural.
- The node schema restricts `structural_category` to the contract's categories and option identifiers to lowercase
  with dashes, and makes `structural` true exactly when a category is set.
- The generated node tables show the structural category instead of a yes/no flag.
- The self-check verifies that `recommended` is one of the options and that a `skip_if` condition uses an option of
  the node it reads.

Checks:

- `CONF-C2`, `CONF-C3` and `CONF-C7` now check the presence of the catalog, the pattern cards and the list of checks.
  `CONF-C1` and `CONF-C4`–`C6` are still reported as not run.
- A capability failure covered by `known_deviations` is reported as a known deviation and does not fail the run.
- `CONF-D10`: every known deviation names a declared skill and one of its capabilities.
- `--principles-path` and the action's `principles-path` input are removed: the contract fixes the path.

## 0.1.0

First release of the hub. Copies generated from 0.1.0-rc.1 stay valid: the principles and the taxonomy did not
change.

Changes since 0.1.0-rc.1:

- `check plugin`, works-on-its-own check (`CONF-S2`):
  - it now also reads text in UTF-16 and single-byte encodings, file and folder names and symbolic link targets;
  - files too large to read are reported as not run;
  - the allowed tokens no longer hide longer names such as `filierai-hub-bridge`.
- `check taxonomy-copy`:
  - it now compares the whole index, except the hub version;
  - it reports extra files of any type.
- `generate taxonomy` deletes only the node files of this hub that the previous index lists, and never a file
  outside the output folder.
- The schema accepts `skills:` left empty.
- The action no longer exports variables to the caller's job, and rejects a `root` that leaves the workspace.

Contents of the release:

- Interface contract 0.2 of the domain plugins, capabilities C1 to C8.
- Common principles 0.2, with the portable part that plugins carry in copy.
- Taxonomy 0.4: ten branches and 69 second-level nodes, one file per node. The values of `scope`, `skip_if`,
  `structural`, `skill` and `planned` are proposals, to be reviewed; options and structural categories are not
  defined yet.
- Schemas of the `filierai.yml` declaration file, of a taxonomy node and of a scenario card.
- Scenario card V1, laboratory equipment register.
- Empty compatibility table.
- The `filierai-hub` command and a reusable GitHub Action, with these features:
  - checks of a plugin: declaration, principles copy, works on its own;
  - presence checks of the declared capabilities, reported as not run, because contract 0.2 does not fix where those
    parts live in a plugin;
  - check of a taxonomy copy;
  - generators of both copies.
