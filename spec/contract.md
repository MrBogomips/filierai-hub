# Interface contract of the domain plugins

Contract version 0.5.

This contract fixes what a domain plugin exposes to whoever consumes its outputs. It was extracted from a real
engineering plugin and tried on the design of a user interface plugin. It stays at 0.x until two real plugins
implement it.

The contract does not name any consumer: it speaks of "the consumer" (principle 15 of the
[common principles](principles.md)).

## 1. How to read it

- **Capabilities.** The contract is a list of capabilities, C1 to C10. A plugin declares which ones it realizes
  (section 10).
- **Mandatory or optional.** C1 and C8 apply to every plugin. The others apply to the skills that declare them: a
  technical writing skill has no rules with identifiers and must not pretend to. C9 is optional and strongly
  recommended (principle 17); C10 is optional.
- **Per skill, not per plugin.** A plugin has several skills, and each realizes its own capabilities.
- **Levels.** "Must" is a condition of conformance. "Recommended" is reported and never fails. "May" is allowed.
  Whatever the contract does not name is free.

## 2. Rules common to all formats

- Text files in the project's repository: Markdown, with a YAML front matter where the file has fields a script
  reads.
- Field names and values in English; the body in the project's language.
- Stable identifiers, never reused.
- The consumer may add fields of its own to the same files: the plugin preserves them and ignores them
  (principle 12).
- A code reference is `path:line` with the commit (principle 8).
- An incompatible change of a format is a major version of the plugin (principle 11) and, if it touches this
  document, of the contract.
- Paths in this contract are relative to the plugin root. `<skill>` is the skill's folder name under `skills/`, the
  same name that keys the skill in the declaration file (C8). The paths are fixed: a plugin whose files are elsewhere
  declares it as a known deviation (section 10).

## 3. C1 · Per-project tailoring (mandatory)

Each skill keeps the project's choices in a file of its own.

- **Must.** One file per skill, in a folder of the plugin inside the project (`.<plugin>/<skill>.md`), created by the
  skill at first use and written only by it. A reviewer neither creates nor writes it.
- **Must.** The values a script reads are the keys of the file's YAML front matter, with stable keys. This is the
  only form: a block of keys and values in the body of the file is not a tailoring format.

```markdown
---
adr_dir: docs/adr                    # keys of the skill's own, documented by the skill
statuses: [proposed, accepted, superseded]
---

## Notes

Prose for people: what the keys cannot say.
```

- **Must.** The skill preserves the keys it does not know (principle 12).
- **Must.** A skill that finds its file in an earlier form rewrites it in this one, keeping every value, and tells
  the person.
- **Must.** Tailoring chooses variants; it does not waive rules (C6).
- **May.** A body in Markdown after the front matter, for notes. Nothing in it is read by a script.

## 4. C2 · Rules with identifier and severity

- **Must.** One catalog per skill, with one row per rule: identifier, severity, text. The catalog is
  `skills/<skill>/references/rules.md`.
- **Must.** Identifier `<PREFIX>-<letter><number>`, with a prefix of the skill's own.
- **Must.** A fixed severity per rule, on three values: `high`, `medium`, `low`. A reviewer does not change it. A
  plugin may add `critical` above `high`, and declares it.
- **Must.** For each rule, in fields separate from the text: where it applies and where it does not; the variants
  tailoring may choose; how it is verified, with an executable check or with the criterion for the reviewer
  (principles 10 and 13).
- **May.** A rule cites a rule of another catalog by identifier, without repeating it. In the same way it cites the
  efficiency patterns it realizes, `EFF-1` to `EFF-6` (section 13).

## 5. C3 · Pattern cards and code references

- **Must.** One card per pattern, with a file name that is the pattern's identifier, and an index that links each
  pattern to its rules. The cards are `skills/<skill>/references/patterns/<pattern>.md`; the index is
  `skills/<skill>/references/patterns/README.md` and links every card by its file name.
- **Must.** The code references of the patterns the project adopted sit in one file per pattern, in the folder the
  tailoring names. Minimal front matter:

```yaml
---
pattern: repository                  # identifier of the card
rules: [DDD-T7]                      # linked rules
reference: src/Seedwork/Persistence/Repository.cs:18
commit: 4f2a9c1
variant: generic-per-aggregate-root  # chosen variant, if the rule has any
---
```

- **Must.** The skill cites the reference when it guides coding, and flags when the referenced file changed since
  the given commit.

## 6. C4 · Survey

On an existing project the skill describes what is there, without judging (principle 4).

- **Must.** A report that describes what is there with `path:line` references, states the commit read and the
  coverage of the reading (read in full, sampled, not read).
- **Per domain.** The plugin fixes the rows of the report. For backend patterns: one row per pattern, with
  identifier, local choice, reference, other occurrences, signatures, variants and absent patterns. For a user
  interface: an inventory with counts of components, raw values and token adoption.
- **Must.** No findings and no severities in a survey report.
- **Must.** Whatever the survey proposes to write is a diff, applied only after the person agrees.

## 7. C5 · Reviewer report

- **Must.** The reviewer works read-only, in a context of its own (principle 3).
- **Must.** A header line with date, scope, decisions read, tailoring used, verdict.
- **Must.** A findings table with these columns, in this order: number, severity, rule, where (`path:line`),
  finding, correction. A defect outside the catalog has `—` as its rule.
- **Must.** Fixed sections, omitted when empty: project exceptions (C6), decisions needed, coverage (read in full,
  sampled, not read). A check that did not run is reported as not run (principle 5).
- **Must.** At the end, the same findings in a block a script can read. The same block closes the report of an
  executable check (C7): `source` says where the finding comes from.

```yaml
findings:
  - {n: 1, source: reviewer, severity: high, rule: DDD-T3, where: "src/Ordering/PlaceOrder.cs:12", waived_by: null}
  - {n: 2, source: check, severity: medium, rule: UI-K3, where: "src/kit/DataTable/DataTable.tsx:14", waived_by: null}
verdict: {high: 1, medium: 1, low: 0}
not_run: []                # declared checks that did not run
```

- **May.** Accompanying sections for the person (explanations, strengths).

## 8. C6 · Decisions and exceptions

- **Must.** Product decisions are recorded once, in a register with one file per decision and a YAML front matter:
  `id`, `title`, `status`, `date`, `scope`, `rule`, links to other decisions, `realizes`.
- **Must.** `status` tells at least proposed from accepted apart; a person changes the status.
- **Must.** `realizes` lists the identifiers of the rules the decision adopts, specializes or waives.
- **Must.** An exception to a rule is an accepted decision with `realizes` on the rule. The reviewer reports it in
  the exceptions section and not among the findings. A decision that is only proposed waives nothing.
- **Must.** A plugin without a register of its own uses the register of an installed plugin that realizes it, or
  leaves the choice open. It does not create a second one (principle 14).

## 9. C7 · Executable checks

- **Must.** Every check the skill declares runs with one command, has a clear-cut outcome in its exit status, and
  tells "failed" from "not run" apart.
- **Must.** The skill declares, for each check, which rules it answers.
- **Must.** The list of checks is `skills/<skill>/references/checks.md`. Its front matter, read by scripts, has one
  entry per check: a stable identifier, the command, the rules it answers. Its schema is
  [`schemas/checks-list.schema.json`](schemas/checks-list.schema.json). The body explains the checks for people.

```yaml
---
checks:
  - id: architecture-tests                 # unique within the skill
    run: "dotnet test tests/Architecture"  # one command, run from the project root
    rules: [DDD-T2, DDD-T5]                # rules it answers
---
```

## 10. C8 · Declaration and conformance (mandatory)

A file at the plugin root, named `filierai.yml`. Its schema is
[`schemas/filierai.schema.json`](schemas/filierai.schema.json).

```yaml
contract: "0.5"            # contract version the plugin follows
principles: "0.5"          # version of the principles it carries in copy
taxonomy: "0.7"            # taxonomy version the nodes refer to
skills:
  ddd-architect:
    capabilities: [C1, C2, C3, C4, C5, C6, C7, C9]
    rule_prefixes: [DDD-S, DDD-T]
    nodes: [domain.contexts, tactical.aggregates, persistence.data-access]
  technical-writing:
    capabilities: [C1]
    nodes: []
decisions_register: adr    # skill that realizes C6, or the name of another plugin
known_deviations:          # declared capabilities not met in full yet; omit when there are none
  - skill: ddd-architect
    capability: C2
    reason: the variants of each rule are in the rule text, not in a field of their own
    closed_by: a variants field in the catalog
```

- **Must.** The plugin carries the generated copy of the principles, with its version, at `PRINCIPLES.md`, and
  verifies it in its own CI.
- **Must.** A declared capability that the skill does not meet in full yet has an entry in `known_deviations`: the
  skill, the capability, what is missing (`reason`) and the change that will close it (`closed_by`). A deviation does
  not make the capability optional: it says what the consumer cannot rely on yet. An entry names a skill of the
  declaration and one of the capabilities that skill declares.
- **Must.** The plugin's CI runs the hub's conformance checks: shape of the declaration, presence of what each
  declared capability requires, principles copy equal to the source, and the "works on its own" scenario.
- **Must.** The plugin does not depend on whoever consumes its outputs and does not know their name (principle 15).

## 11. C9 · Execution traces (optional, strongly recommended)

A plugin shows how it works (principle 17): where the harness names a place for traces, the plugin's skills and
scripts record their runs there. The traces let the harness be measured over time. The plugin only writes them:
collecting, keeping and reading them belongs to whoever set the place.

- **Must.** The place is the folder named by the environment variable `HARNESS_TRACE_DIR`, an absolute path. When
  the variable is unset or empty, the plugin writes no trace and creates no file.
- **Must.** The plugin appends its events to `<plugin>.jsonl` in that folder, where `<plugin>` is the `name` in the
  plugin's manifest, `.claude-plugin/plugin.json`. It creates the folder and the file when they are missing, and
  never rewrites or deletes events that are already there.
- **Must.** The file is JSON Lines in UTF-8: one event per line, each a JSON object, each line ended by a line feed
  alone, on every platform: a writer on Windows opens the file so that no carriage return is added.
  An event is written at the end of the run it describes, whole and with its line feed, in a single write on a file
  opened for appending: runs in parallel then do not mix their lines.
- **Must.** An event has these fields. Its schema is
  [`schemas/trace-event.schema.json`](schemas/trace-event.schema.json).

  | Field | Value |
  |-------|-------|
  | `plugin` | name of the plugin, as in its manifest |
  | `version` | version of the plugin that ran |
  | `skill` | folder name of the skill that ran, or that the script ran for |
  | `script` | path of the script that ran, relative to the plugin root, with `/` as the separator |
  | `start` | when the run started, in UTC: `YYYY-MM-DDThh:mm:ssZ`, with optional fractional seconds |
  | `duration_ms` | how long it took, in whole milliseconds |
  | `outcome` | `ok` (ran and succeeded), `failed` (ran and did not succeed) or `not_run` (could not run) |
  | `phases` | optional: the steps of the run, in order, each with `name`, `duration_ms` and an optional `outcome` |

  An event names a `skill`, a `script`, or both: a script that runs for a skill names both.

  Every run writes its own event. When a skill runs scripts, the skill's event covers its whole run, scripts
  included, and each script writes an event too: the durations of a skill and of its scripts are not to be added.
  The durations of the phases need not add up to `duration_ms`. A phase without `outcome` states none.

```json
{"plugin": "eng-skills", "version": "0.12.0", "skill": "adr", "script": "skills/adr/scripts/adr_index.py", "start": "2026-12-10T09:30:00Z", "duration_ms": 412, "outcome": "ok"}
{"plugin": "eng-skills", "version": "0.12.0", "skill": "ddd-architect", "start": "2026-12-10T09:31:07.250Z", "duration_ms": 184000, "outcome": "ok", "phases": [{"name": "survey", "duration_ms": 61000}, {"name": "review", "duration_ms": 123000, "outcome": "ok"}]}
```

- **Must.** `not_run` is never written as `ok` (principle 5).
- **Must.** Writing a trace never changes what the skill or the script does: a trace that cannot be written is
  dropped, and the exit status and the output stay the same.
- **Must.** An event holds names, times and outcomes only: no content of the project, no secrets, no personal data.
- **May.** A plugin adds fields of its own to an event. Whoever reads the traces ignores the fields it does not know
  (principle 12).
- **Conformance.** A plugin none of whose skills declares C9 conforms: the checks report a recommendation and do not
  fail. A skill that declares C9 belongs to a plugin whose code names the variable: the check finds the name in a
  code file, documentation excluded, and cannot tell which skill uses it. The events are written at run time:
  the plugin's CI checks them by running a script with the variable set and then
  `filierai-hub check traces --path <folder>`.

## 12. Taxonomy nodes: structural categories, options and retired nodes

The taxonomy has its own version and its own node format (`schemas/taxonomy-node.schema.json`). This section fixes
the values of a node that a plugin and the consumer both read.

- **Structural categories.** A node that usually falls in a structural category names one in
  `structural_category`, from this closed list:

  | Identifier | Category |
  |------------|----------|
  | `transaction-boundaries` | transactional boundaries |
  | `consistency-ordering` | consistency and event ordering |
  | `public-contracts` | public contracts |
  | `data-schema` | data schema and migrations |
  | `security-authorization` | security and authorization |

  A node is structural (`structural: true`) exactly when it has a category. A new category is a change of this
  contract.
- **Options.** `options` lists the identifiers of the choices a node offers, in lowercase with dashes, unique within
  the node. `recommended` is one of them, or empty when no option is recommended for every project. An empty
  `options` means the answer is open: a list or a description, not a choice among fixed values. A `skip_if`
  condition on a node with options compares with one of them.
- **May.** A plugin records, in its own decisions, a choice outside the options of a node. The node's options do not
  limit the project's choices: they fix the identifiers the interview and the reports use.
- **Retired nodes.** A node that leaves the taxonomy keeps its file, with `status: retired`, and its identifier is
  never reused. `replaced_by` names the node that takes its place, when there is one. A plugin does not list a
  retired node in its declaration. The consumer does not ask a retired node, and moves an answer already recorded
  for it to the node in `replaced_by`.

## 13. Proportionate verification (principle 18)

Principle 18 is mandatory for the skills that plan or run tests, CI, checks and scripts.

- **Must.** Such a skill sizes every verification to the change it checks, and says where the full verification
  runs: a reduced verification moves the full one, it does not remove it.
- **Must.** The skill applies the [efficiency patterns](efficiency-patterns.md), `EFF-1` to `EFF-6`, that fit its
  domain, and its rules cite the patterns they realize by identifier (C2).
- **Verification.** No conformance check verifies this section: a reviewer does (principle 13), with the patterns as
  the criterion.

## 14. C10 · Domain knowledge base (optional)

The long-term memory of a product's domain: what the words mean, which rules hold, how the business works and why.
In this section paths are relative to the root of the product's repository.

- **Must.** The base is a folder of Markdown files, `docs/domain/` by default. A project that keeps it elsewhere
  names the folder in the key `domain_dir` of the tailoring (C1) of the skill that declares C10.
- **Must.** The skill that writes the base declares C10, and no other skill of the plugin does. A reader finds the
  folder from the declaration: the skill that declares C10, then its tailoring.
- **Must.** One file per entry, directly in the folder. The file name without `.md` is the entry's identifier, in the
  project's language: ASCII lowercase letters and digits, with dashes. A term with two meanings is two entries, each
  with its context in the name: `lending-account`, `billing-account`. `README.md` is not an entry.
- **Must.** The front matter gives the `type` of the entry, from this closed list:

  | `type` | The entry says |
  |--------|----------------|
  | `concept` | what a term of the domain means |
  | `rule` | what must always hold: a business rule or an invariant |
  | `process` | how work moves from a trigger to an outcome |
  | `actor` | who takes part, and what they may do or answer for |
  | `business-choice` | what the business chose, why, and what it rejected |

- **Must.** The body starts with the name of the entry, as a level 1 heading written `# Name`.
- **Must.** An entry links another with a Markdown link to its file, `[Loan](loan.md)`. The front matter does not
  repeat the links.
- **May.** An entry lists the code that realizes it, in the form of C3. `references` holds one `path:line` per place,
  each in the narrowest file that realizes the entry. `commit` is the commit at which the entry was last compared
  with that code: one that stays in the history of the main branch, so with squash merges the commit the pull request
  starts from.

```markdown
---
type: rule
references:
  - src/lending/loan.py:8
commit: "4f2a9c1"                    # always quoted: YAML reads some commits as numbers
---

# Loan limit

A [member](member.md) holds at most five open [loans](loan.md). The limit counts overdue loans too.
```

- **Must.** A change of the code that changes what an entry says updates the entry in the same pull request.
- **Must.** An entry that no longer holds is corrected or deleted: its history is the repository's. A rename is a
  deletion and a new entry, and the same pull request corrects the links to it.
- **Must.** A choice about the business is an entry; a choice about how the software is built is a decision (C6). A
  decision that follows from a business choice links its entry and does not repeat it (principle 14).
- **Verification.** `filierai-hub check domain-kb`, run on the product, fails when:
  - a file name is not an identifier, or an entry sits in a subfolder;
  - the front matter does not match [`schemas/domain-entry.schema.json`](schemas/domain-entry.schema.json);
  - the first line of the body that is not blank is not a heading `# Name`;
  - a relative link to a `.md` file of the folder does not resolve, anchors ignored. Links in code fences and
    code spans, and links that leave the folder, are not checked;
  - a reference names a file that does not exist, or a line beyond its end.

  When a referenced file changed both after `commit` and after the last commit that touched the entry, the check
  recommends comparing the entry with the code again, and does not fail. Without the full history, or when `commit`
  or the referenced file is not in it, this part is reported as not run.

[`examples/domain-kb/`](examples/domain-kb/docs/domain/) is a small synthetic base.

## 15. Descriptions of skills and agents (recommended)

The descriptions of every installed skill and agent are loaded in every session, and share a limited space: beyond
it some are left out, and a skill without its description is rarely chosen.

- **Recommended.** The `description` of a skill or an agent has at most 600 characters. The checks report a longer
  one as a recommendation and do not fail.

## 16. Contract versions

- In 0.x every minor version may be incompatible. From 1.0 semver applies.
- Adding an optional capability or an optional field is a minor change.
- The consumer reads `contract` and, on a version it does not know, warns and carries on.
