# Taxonomy of the suite: first two levels

Taxonomy version 0.6.

The taxonomy is the shared map of the architecture choices a project makes. Each node is a choice with a guiding
question and one domain plugin that carries its method. The suite's coordinating plugin uses it to interview a
project; each domain plugin lists in its declaration file the nodes it covers.

## How to read a node

Each node is a file in this folder, named after its identifier, with a YAML front matter that scripts read and a
Markdown body for people and agents.

| Field | Meaning |
|-------|---------|
| `id` | stable identifier, lowercase with dots and dashes; never reused |
| `level` | 1 for the eleven branches, 2 for the nodes below them |
| `type` | `ABB` (architecture building block: what is needed) or `SBB` (solution building block: what realizes it); none for branches |
| `scope` | entry scope of the interview: `architecture`, `backend`, `frontend`, `platform`, `security`, `integration` |
| `parent` | the branch of a second-level node |
| `question` | the guiding question |
| `options` | identifiers of the options of the choice, lowercase with dashes; empty when the answer is open (a list or a description, not a choice) |
| `recommended` | one of the options, or empty when none is recommended for every project; empty for every node in this version |
| `skip_if` | conditions on other nodes under which the node is skipped, as `<node> == <value>` or `<node> != <value>` |
| `structural` | whether the node falls in a structural category; true exactly when `structural_category` is set |
| `structural_category` | which one, from the closed list of the contract (section 12): `transaction-boundaries`, `consistency-ordering`, `public-contracts`, `data-schema`, `security-authorization` |
| `plugin` | the domain plugin that carries the method |
| `skill` | the skill that carries it, when known |
| `planned` | true when that plugin or skill is planned and does not exist yet |
| `rules` | identifiers of the plugin's rules for the node |
| `last_verified` | date of the last review of the node |
| `order` | position in the source order |
| `status` | `retired` on a node that left the taxonomy; absent on an active node |
| `replaced_by` | on a retired node, the active node that takes its place |

The values of `scope`, `skip_if`, `options`, `skill` and `planned` in this version are proposals, to be reviewed
with the maintainer of the suite. The structural categories are assigned by the maintainer. A `skip_if` condition on
a node with options compares with one of them; the hub's self-check verifies it, and that `recommended` is one of the
options.

## Rules

- Every SBB node depends on one or more ABB nodes: it is asked only after the need is decided.
- The taxonomy has its own version. A consumer carries a copy generated from a hub release
  (`filierai-hub generate taxonomy --out <folder>`) and checks it in its CI
  (`filierai-hub check taxonomy-copy --path <folder>`). Each domain plugin lists in its declaration file the nodes it
  covers.
- A change (a new node, a retired node, a change of plugin) is a pull request in this hub that lists the affected
  plugins. An identifier is never reused: a retired node keeps its file with `status: retired`, and `replaced_by`
  names the node that takes its place. A retired node is not asked, is not listed in a declaration and is left out
  of the tables and counts below; an answer recorded for it moves to its replacement. The generated copy carries
  the retired nodes too, so that a consumer can migrate.
- On a node whose plugin or skill is planned and does not exist yet, the interview only asks the guiding question,
  records the choice and states that the method is missing. In this version such nodes are declared and not
  detailed beyond the second level.
- Domain plugins: eng-skills (architecture, domain, code, tactical patterns, persistence, integration, testing), ui-skills (user
  interface), sec-skills (security), ops-skills (platform and operations). The `cicd-pipelines` skill stays in
  eng-skills until ops-skills provides `delivery`.
- Skip conditions live in the node. All of `tactical` is skipped when `domain.approach` is not DDD; all of
  `frontend` is skipped when the project has no user interface. No node of `persistence` is skipped: a project
  stores data whatever its domain approach.
- Every node carries the date of its last review, so that the interview can flag stale nodes.
- Only the `tactical` and `persistence` branches will go below the second level, down to the project's seedwork
  code: for `persistence.data-access`, the repository, unit of work and outbox nodes. They are not part of this
  version.

## Counts

Eleven first-level branches and 69 second-level nodes: 55 ABB and 14 SBB; 24 fall in a structural category: 6 in
`transaction-boundaries`, 6 in `consistency-ordering`, 4 in `public-contracts`, 2 in `data-schema`, 6 in
`security-authorization`.
By plugin: 42 nodes for eng-skills, 15 for ops-skills, 6 for sec-skills, 6 for ui-skills. 30 nodes belong to a
plugin or skill that is planned and does not exist yet; `platform.pipeline` will move from eng-skills to ops-skills.
Four more nodes are retired and not counted.

## Retired nodes

| Retired node | Replaced by | Since taxonomy |
|--------------|-------------|----------------|
| `tactical.persistence` | `persistence.data-access` | 0.6 |
| `tactical.concurrency` | `persistence.concurrency` | 0.6 |
| `tactical.orm` | `persistence.orm` | 0.6 |
| `tactical.database` | `persistence.database` | 0.6 |

The four nodes kept their question, options and structural category. In the `tactical` branch two of them,
`tactical.concurrency` and `tactical.database`, were skipped when `domain.approach` was not DDD: a project that
skipped them has no answer to move, and answers the new nodes as new questions.

## Planned skills for the nodes without a method

| Plugin | Skill | Nodes |
|--------|-------|-------|
| eng-skills | `api-design` | `integration.api-style`, `integration.contracts`, `frontend.api-contract` (as the source) |
| eng-skills | `test-strategy` | `testing.strategy`, `testing.unit`, `testing.integration`, `testing.end-to-end`, `testing.data`, `testing.tools` |
| ui-skills | `ui-setup`, `ui-tokens`, `ui-feature`, `ui-kit`, `ui-prototype`, `ui-check` | the `frontend` nodes; `frontend.api-contract` as a user |
| sec-skills | `access-control` | `security.authentication`, `security.authorization`, `security.identity-provider` |
| sec-skills | `data-protection` | `security.data-protection`, `security.audit` |
| sec-skills | `supply-chain` | `security.supply-chain` |
| ops-skills | `delivery` | `platform.branching`, `platform.pipeline`, `platform.ci-product` |
| ops-skills | `observability` | `operations.logging`, `operations.metrics-tracing`, `operations.observability-stack`, `operations.performance` |
| ops-skills | `environments` | `platform.environments`, `platform.configuration`, `platform.hosting`, `platform.iac`, `architecture.deployment-units`, `integration.broker`, `integration.gateway` |
| ops-skills | `resilience` | `operations.resilience`, `operations.data-lifecycle` |

## Nodes

The tables below are generated from the node files by `filierai-hub selfcheck --fix`; do not edit them.

<!-- generated:nodes:begin -->

### 1. `architecture` · Global application architecture

| Node | Type | Guiding question | Structural category | Plugin | Skill | Planned |
|------|------|------------------|---------------------|--------|-------|---------|
| `architecture.style` | ABB | Monolith, modular monolith, microservices, data pump or a mix? | transaction-boundaries | eng-skills | — | no |
| `architecture.boundaries` | ABB | Which modules or contexts are there, and who owns what? | transaction-boundaries | eng-skills | — | no |
| `architecture.communication` | ABB | Synchronous, asynchronous, event-driven: between which parts, and why? | consistency-ordering | eng-skills | — | no |
| `architecture.consistency` | ABB | Where is strong consistency needed, and where is eventual consistency enough? | consistency-ordering | eng-skills | — | no |
| `architecture.tenancy` | ABB | One customer or many, and with which isolation? | security-authorization | eng-skills | — | no |
| `architecture.repo-layout` | SBB | One repository or several, and which folder layout? | — | eng-skills | — | no |
| `architecture.deployment-units` | SBB | How many deployment units, and how do they map to the modules? | — | ops-skills | environments | yes |

### 2. `domain` · Domain modeling

| Node | Type | Guiding question | Structural category | Plugin | Skill | Planned |
|------|------|------------------|---------------------|--------|-------|---------|
| `domain.approach` | ABB | DDD, Transaction Script or CRUD, and for which parts? | — | eng-skills | — | no |
| `domain.subdomains` | ABB | Which subdomains are core, supporting or generic? | — | eng-skills | — | no |
| `domain.contexts` | ABB | Which bounded contexts, and which context map between them? | public-contracts | eng-skills | — | no |
| `domain.language` | ABB | Is there a glossary, and who maintains it? | — | eng-skills | — | no |
| `domain.invariants` | ABB | Which rules must the model guarantee, and where? | transaction-boundaries | eng-skills | — | no |

### 3. `code` · Code organization

| Node | Type | Guiding question | Structural category | Plugin | Skill | Planned |
|------|------|------------------|---------------------|--------|-------|---------|
| `code.layering` | ABB | Clean, hexagonal, vertical slice or layered? | — | eng-skills | — | no |
| `code.dependency-rule` | ABB | Who may depend on whom, and how is it verified? | — | eng-skills | — | no |
| `code.application-layer` | ABB | Use cases, handlers, pipelines: which shape, and who owns the transaction? | transaction-boundaries | eng-skills | — | no |
| `code.solid` | ABB | Which principles are adopted, and how strictly? | — | eng-skills | — | no |
| `code.cross-cutting` | ABB | Logging, validation, authorization, errors: where do they live? | — | eng-skills | — | no |
| `code.conventions` | SBB | Names, folders, style, analyzers. | — | eng-skills | — | no |

### 4. `tactical` · Tactical patterns

| Node | Type | Guiding question | Structural category | Plugin | Skill | Planned |
|------|------|------------------|---------------------|--------|-------|---------|
| `tactical.aggregates` | ABB | How are aggregates and roots designed, and with which boundaries? | transaction-boundaries | eng-skills | — | no |
| `tactical.entities-values` | ABB | Entities, value objects, typed identifiers, enumerations: which forms? | — | eng-skills | — | no |
| `tactical.domain-events` | ABB | Domain events: when, and how do they leave the module? | consistency-ordering | eng-skills | — | no |
| `tactical.domain-services` | ABB | When does a rule belong in a domain service? | — | eng-skills | — | no |
| `tactical.read-side` | ABB | CQRS, projections, direct queries: how is data read? | — | eng-skills | — | no |

### 5. `persistence` · Persistence

| Node | Type | Guiding question | Structural category | Plugin | Skill | Planned |
|------|------|------------------|---------------------|--------|-------|---------|
| `persistence.data-access` | ABB | Repository, Unit of Work, direct access: for which model? | transaction-boundaries | eng-skills | — | no |
| `persistence.concurrency` | ABB | Optimistic or pessimistic concurrency, and where does the token live? | consistency-ordering | eng-skills | — | no |
| `persistence.orm` | SBB | Which ORM or data access, and with which mapping conventions? | — | eng-skills | — | no |
| `persistence.database` | SBB | Which database, which migrations, and who approves them? | data-schema | eng-skills | — | no |

### 6. `integration` · Integration and messaging

| Node | Type | Guiding question | Structural category | Plugin | Skill | Planned |
|------|------|------------------|---------------------|--------|-------|---------|
| `integration.api-style` | ABB | REST, gRPC, GraphQL: which style, and which error format? | public-contracts | eng-skills | api-design | yes |
| `integration.contracts` | ABB | How are public contracts versioned and verified? | public-contracts | eng-skills | api-design | yes |
| `integration.messaging` | ABB | Is a broker needed? For which exchanges, with which delivery and ordering guarantees? | consistency-ordering | eng-skills | — | no |
| `integration.idempotency` | ABB | How are consumers and commands made idempotent? | consistency-ordering | eng-skills | — | no |
| `integration.external-systems` | ABB | Which external systems, with which ports and adapters? | — | eng-skills | — | no |
| `integration.scheduling` | ABB | Scheduled jobs and long-running processes: how and where? | — | eng-skills | — | no |
| `integration.broker` | SBB | Which broker: cloud-managed or self-hosted, and which product? | — | ops-skills | environments | yes |
| `integration.gateway` | SBB | Is a gateway or a backend-for-frontend needed, and which one? | — | ops-skills | environments | yes |

### 7. `frontend` · User interface

| Node | Type | Guiding question | Structural category | Plugin | Skill | Planned |
|------|------|------------------|---------------------|--------|-------|---------|
| `frontend.flows` | ABB | User journeys, information architecture, edge states. | — | ui-skills | — | no |
| `frontend.tokens` | ABB | Which semantic tokens, and which single source? | — | ui-skills | — | no |
| `frontend.kit` | ABB | Own kit or a base kit, and how is it extended? | — | ui-skills | — | no |
| `frontend.composition` | ABB | Boundary between kit and application; state, routing, calls. | — | ui-skills | — | no |
| `frontend.accessibility` | ABB | Which accessibility level, and how is it verified? | — | ui-skills | — | no |
| `frontend.api-contract` | ABB | How are contracts shared with the backend? | public-contracts | eng-skills | api-design | yes |
| `frontend.stack` | SBB | Framework, language, build and test tools. | — | ui-skills | — | no |

### 8. `testing` · Testing

| Node | Type | Guiding question | Structural category | Plugin | Skill | Planned |
|------|------|------------------|---------------------|--------|-------|---------|
| `testing.strategy` | ABB | Which test levels, and in which proportion? | — | eng-skills | test-strategy | yes |
| `testing.architecture` | ABB | Which decisions become architecture tests? | — | eng-skills | — | no |
| `testing.unit` | ABB | What is a unit here, and what is replaced by test doubles? | — | eng-skills | test-strategy | yes |
| `testing.integration` | ABB | Real or simulated database and broker, and how are they isolated? | — | eng-skills | test-strategy | yes |
| `testing.end-to-end` | ABB | Which critical flows, in which environment? | — | eng-skills | test-strategy | yes |
| `testing.data` | ABB | Test data: builders, fixtures, anonymization. | — | eng-skills | test-strategy | yes |
| `testing.tools` | SBB | Test, assertion and coverage libraries. | — | eng-skills | test-strategy | yes |

### 9. `platform` · DevOps and platform

| Node | Type | Guiding question | Structural category | Plugin | Skill | Planned |
|------|------|------------------|---------------------|--------|-------|---------|
| `platform.branching` | ABB | Which branches, which protections, and who approves? | — | ops-skills | delivery | yes |
| `platform.pipeline` | ABB | Which CI/CD stages, which path filters, which blocking checks? | — | eng-skills | cicd-pipelines | no |
| `platform.environments` | ABB | Which environments, and how is a release promoted? | — | ops-skills | environments | yes |
| `platform.configuration` | ABB | Configuration and secrets: where do they live, and who rotates them? | security-authorization | ops-skills | environments | yes |
| `platform.hosting` | SBB | Cloud or on premises; which provider; containers, functions or machines. | — | ops-skills | environments | yes |
| `platform.iac` | SBB | Infrastructure as code: with which tool? | — | ops-skills | environments | yes |
| `platform.ci-product` | SBB | Which CI/CD product. | — | ops-skills | delivery | yes |

### 10. `security` · Security and authorization

| Node | Type | Guiding question | Structural category | Plugin | Skill | Planned |
|------|------|------------------|---------------------|--------|-------|---------|
| `security.authentication` | ABB | Who authenticates, and with which protocol? | security-authorization | sec-skills | access-control | yes |
| `security.authorization` | ABB | Roles, permissions, data rules: where are they enforced? | security-authorization | sec-skills | access-control | yes |
| `security.data-protection` | ABB | Personal data, encryption, retention. | security-authorization | sec-skills | data-protection | yes |
| `security.audit` | ABB | What is traced, and for how long? | security-authorization | sec-skills | data-protection | yes |
| `security.supply-chain` | ABB | Dependencies, SBOM, scans. | — | sec-skills | supply-chain | yes |
| `security.identity-provider` | SBB | Which identity provider. | — | sec-skills | access-control | yes |

### 11. `operations` · Data, observability, performance

| Node | Type | Guiding question | Structural category | Plugin | Skill | Planned |
|------|------|------------------|---------------------|--------|-------|---------|
| `operations.logging` | ABB | Structured logs: what, at which level, with which correlations? | — | ops-skills | observability | yes |
| `operations.metrics-tracing` | ABB | Metrics and traces: which signals matter? | — | ops-skills | observability | yes |
| `operations.performance` | ABB | Which performance targets, and how are they measured? | — | ops-skills | observability | yes |
| `operations.resilience` | ABB | Retries, timeouts, circuit breakers, degradation. | — | ops-skills | resilience | yes |
| `operations.data-lifecycle` | ABB | Backup, archiving, data migration. | data-schema | ops-skills | resilience | yes |
| `operations.reporting` | ABB | Reports and analytics: on the live system or on a copy? | — | eng-skills | — | no |
| `operations.observability-stack` | SBB | Which products for logs, metrics and traces. | — | ops-skills | observability | yes |

<!-- generated:nodes:end -->
