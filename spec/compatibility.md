# Compatibility table

Which release of each plugin follows which version of the contract, the principles and the taxonomy. A row is added
when an integration gate of the suite closes, in the same pull request that records it. Gates are numbered in order:
I1 is the first.

The coordinating plugin consumes the contract and declares none: its row has no contract version.

| Plugin | Plugin release | Contract | Principles | Taxonomy | Hub release | Gate | Date |
|--------|----------------|----------|------------|----------|-------------|------|------|
| eng-skills | 0.11.0 | 0.3 | 0.3 | 0.5 | 0.2.0 | I1 | 2026-12-10 |
| ui-skills | 0.1.0 | 0.3 | 0.3 | 0.5 | 0.2.0 | I1 | 2026-12-10 |
| sec-skills | 0.1.0 | 0.3 | 0.3 | 0.5 | 0.2.0 | I1 | 2026-12-10 |
| ops-skills | 0.1.0 | 0.3 | 0.3 | 0.5 | 0.2.0 | I1 | 2026-12-10 |
| filierai | 0.1.0 | — | 0.3 | 0.5 | 0.2.0 | I1 | 2026-12-10 |
| eng-skills | 0.12.0 | 0.4 | 0.5 | 0.6 | 0.3.0 | I2 | 2026-12-10 |
| ui-skills | 0.2.0 | 0.4 | 0.5 | 0.6 | 0.3.0 | I2 | 2026-12-10 |
| sec-skills | 0.2.0 | 0.4 | 0.5 | 0.6 | 0.3.0 | I2 | 2026-12-10 |
| ops-skills | 0.2.0 | 0.4 | 0.5 | 0.6 | 0.3.0 | I2 | 2026-12-10 |
| filierai | 0.2.0 | — | 0.5 | 0.6 | 0.3.0 | I2 | 2026-12-10 |

Contract 0.4, principles 0.5 and taxonomy 0.6 come with hub release 0.3.0. The releases of gate I2 follow them, and
each of the five installs cleanly. Hub release 0.3.1 changes none of the three: a plugin pinned to 0.3.0 keeps
passing. Contract 0.5 and taxonomy 0.7 come with hub release 0.4.0, principles unchanged: no plugin release follows
them yet, and a plugin on contract 0.4 stays pinned to 0.3.x.
