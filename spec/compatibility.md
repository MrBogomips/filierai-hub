# Compatibility table

Which release of each plugin follows which version of the contract, the principles and the taxonomy. A row is added
when an integration gate of the suite closes, in the same pull request that records it. Gates are numbered in order:
I1 is the first. Rows with no gate list releases completed outside one, the current ones when the row was added: the
date is the release date, and the row does not say that a gate verified the releases together.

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
| filierai | 0.5.1 | — | 0.5 | 0.7 | 0.4.0 | — | 2026-12-22 |
| sec-skills | 0.3.1 | 0.5 | 0.5 | 0.7 | 0.4.0 | — | 2026-12-23 |
| ui-skills | 0.3.0 | 0.5 | 0.5 | 0.7 | 0.4.0 | — | 2026-12-23 |
| ops-skills | 0.4.0 | 0.5 | 0.5 | 0.7 | 0.4.0 | — | 2026-12-23 |
| eng-skills | 0.15.0 | 0.5 | 0.5 | 0.7 | 0.4.0 | — | 2026-12-25 |

Contract 0.4, principles 0.5 and taxonomy 0.6 come with hub release 0.3.0. The releases of gate I2 follow them, and
each of the five installs cleanly. Hub release 0.3.1 changes none of the three: a plugin pinned to 0.3.0 keeps
passing.

Contract 0.5 and taxonomy 0.7 come with hub release 0.4.0, principles unchanged. eng-skills follows them from 0.14.0,
ops-skills, sec-skills and ui-skills from 0.3.0. Each of the five releases in the rows without a gate installs cleanly
from scratch. filierai 0.5.1 works with plugins on contracts 0.4 and 0.5, and resolves eng-skills 0.15.0 on its own. A
plugin on contract 0.4 stays pinned to 0.3.x.

Hub release 0.4.1 changes none of the three versions: a plugin pinned to 0.4.0 keeps passing, and passes 0.4.1 with
the same declaration. A copy of the taxonomy generated from 0.4.0 is regenerated when its pin moves to 0.4.1, because
the content of the nodes changed.
