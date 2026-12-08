# Interface contract of the domain plugins

Contract version 0.3.

This contract fixes what a domain plugin exposes to whoever consumes its outputs. It was extracted from a real
engineering plugin and tried on the design of a user interface plugin. It stays at 0.x until two real plugins
implement it.

The contract does not name any consumer: it speaks of "the consumer" (principle 15 of the
[common principles](principles.md)).

## 1. How to read it

- **Capabilities.** The contract is a list of capabilities, C1 to C8. A plugin declares which ones it realizes
  (section 10).
- **Mandatory or optional.** C1 and C8 apply to every plugin. The others apply to the skills that declare them: a
  technical writing skill has no rules with identifiers and must not pretend to.
- **Per skill, not per plugin.** A plugin has several skills, and each realizes its own capabilities.
- **Levels.** "Must" is a condition of conformance. "May" is allowed. Whatever the contract does not name is free.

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
- **Must.** Values read by a script sit in a delimited block of keys and values, with stable keys.
- **Must.** Tailoring chooses variants; it does not waive rules (C6).
- **May.** Prose sections for notes.

## 4. C2 · Rules with identifier and severity

- **Must.** One catalog per skill, with one row per rule: identifier, severity, text. The catalog is
  `skills/<skill>/references/rules.md`.
- **Must.** Identifier `<PREFIX>-<letter><number>`, with a prefix of the skill's own.
- **Must.** A fixed severity per rule, on three values: `high`, `medium`, `low`. A reviewer does not change it. A
  plugin may add `critical` above `high`, and declares it.
- **Must.** For each rule, in fields separate from the text: where it applies and where it does not; the variants
  tailoring may choose; how it is verified, with an executable check or with the criterion for the reviewer
  (principles 10 and 13).
- **May.** A rule cites a rule of another catalog by identifier, without repeating it.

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
contract: "0.3"            # contract version the plugin follows
principles: "0.2"          # version of the principles it carries in copy
taxonomy: "0.5"            # taxonomy version the nodes refer to
skills:
  ddd-architect:
    capabilities: [C1, C2, C3, C4, C5, C6, C7]
    rule_prefixes: [DDD-S, DDD-T]
    nodes: [domain.contexts, tactical.aggregates, tactical.persistence]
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

## 11. Taxonomy nodes: structural categories and options

The taxonomy has its own version and its own node format (`schemas/taxonomy-node.schema.json`). This section fixes
the two values of a node that a plugin and the consumer both read.

- **Structural categories.** A node that usually falls in a structural category names one in
  `structural_category`, from this closed list:

  | Identifier | Category |
  |------------|----------|
  | `transaction-boundaries` | transactional boundaries |
  | `consistency-ordering` | consistency and event ordering |
  | `public-contracts` | public contracts |
  | `data-schema` | data schema and migrations |
  | `security-authorization` | security and authorization |

  A node with a category is a structural node (`structural: true`). A node without one is not structural, unless its
  category is still to be assigned. A new category is a change of this contract.
- **Options.** `options` lists the identifiers of the choices a node offers, in lowercase with dashes, unique within
  the node. `recommended` is one of them, or empty when no option is recommended for every project. An empty
  `options` means the answer is open: a list or a description, not a choice among fixed values. A `skip_if`
  condition on a node with options compares with one of them.
- **May.** A plugin records, in its own decisions, a choice outside the options of a node. The node's options do not
  limit the project's choices: they fix the identifiers the interview and the reports use.

## 12. Contract versions

- In 0.x every minor version may be incompatible. From 1.0 semver applies.
- Adding an optional capability or an optional field is a minor change.
- The consumer reads `contract` and, on a version it does not know, warns and carries on.
