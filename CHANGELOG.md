# Changelog

## 0.1.0 (unreleased; release candidate 0.1.0-rc.1)

First release of the hub.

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
