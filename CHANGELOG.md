# Changelog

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
