# Efficiency patterns for verifications

Part of contract 0.4.

These patterns say how to apply principle 18 of the [common principles](principles.md):

> Every verification is proportionate to the change it checks. What is saved is computation and model work, not
> quality: the full verification does not disappear, it moves to where the risk calls for it.

The principle is mandatory for the skills that plan or run tests, CI, checks and scripts, and a reviewer verifies it
([contract](contract.md), section 13). It covers both kinds of cost: computation, in local and remote CI, and the
work of the model.

Each plugin chooses which patterns it realizes. Its rules cite them by identifier, as they cite the decisions they
realize (principle 7). The identifiers `EFF-1` to `EFF-6` never change and are never reused. Like the principles,
this text does not name any consumer of the plugins' outputs.

## The patterns

| ID | Pattern | What it asks |
|----|---------|--------------|
| EFF-1 | Selection by blast radius | The verifications to run are chosen from the diff against the last verification that ran: the components the change touches, and whatever depends on them. An unknown path, a diff that cannot be computed, or no record of the last verification makes everything run. |
| EFF-2 | Verification by branch role | The tailoring declares the branches (for example development, acceptance, pre-production, production) and how deep the verification is on each. Before a promotion to pre-production or production the verification is the fullest one, and it blocks. On the development branch light same-day integrations are allowed: a style fix merges quickly, and its end-to-end tests wait for the scheduled run. For the acceptance branch the team decides; the model advises. |
| EFF-3 | Incremental scheduled run | The scheduled run, typically nightly, verifies what changed since the last scheduled run that succeeded, not the whole repository. With no earlier successful run it verifies everything. |
| EFF-4 | Repetitive work goes to scripts | Work that repeats in the same way (counting, comparing, reading a diff, checking a format) is done by a script, not by the model. The script works incrementally, and only on what changed. |
| EFF-5 | Recorded escape | A defect that slipped through a reduced verification, and that the scheduled run or a promotion found later, is recorded as a scope miss. It corrects the selection, with a test of the case. |
| EFF-6 | Measured optimization | Every optimization of the verifications is an experiment: it is measured against a baseline, with the traces of principle 17, and it is reverted if it makes things worse. |

## Example

A Markdown file changes.

- The software's tests do not run.
- The documentation site is built, but only if the file is one of its sources.
- Otherwise only the checks on the form of the file run, for example the front matter a contract requires.
