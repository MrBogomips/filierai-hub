# Changelog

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
