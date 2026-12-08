# Proposal: structural categories and options of the taxonomy nodes

Status: proposal, for the maintainer of the suite to decide node by node. Taxonomy 0.5.

Contract 0.3 (section 11) fixes five structural categories. Each node of the taxonomy either falls in one of them or
is not structural. This file proposes a category for each of the 69 second-level nodes, with the reason, and lists the
options that the node files of this release carry.

- The categories are **not** written in the node files yet: every node keeps `structural_category: null` until the
  maintainer assigns it. The assignments then go into the node files, and this file is removed.
- The options **are** in the node files, so that the diff shows them. Change them in the review like any other line.
- The proposal keeps the `structural` flag of taxonomy 0.4: the 24 structural nodes get a category, the other 45 none.
  Where another category is a reasonable alternative, the reason names it.
- "Open" in the options column means the answer is a list or a description, not a choice among fixed values.

| Category | Meaning | Nodes proposed |
|----------|---------|----------------|
| `transaction-boundaries` | transactional boundaries | 6 |
| `consistency-ordering` | consistency and event ordering | 6 |
| `public-contracts` | public contracts | 4 |
| `data-schema` | data schema and migrations | 2 |
| `security-authorization` | security and authorization | 6 |
| none | not structural | 45 |

## `architecture`

| Node | Proposed category | Reason | Options |
|------|-------------------|--------|---------|
| `architecture.style` | `transaction-boundaries` | Splitting the system fixes which writes can still share one transaction. | `monolith`, `modular-monolith`, `microservices`, `data-pump`, `mixed` |
| `architecture.boundaries` | `transaction-boundaries` | Module ownership sets how far a transaction may reach; a change moves data between owners. | `by-subdomain`, `by-business-capability`, `by-team`, `single-module` |
| `architecture.communication` | `consistency-ordering` | The style decides when other parts see a change, and in which order. | `synchronous`, `asynchronous-messaging`, `event-driven`, `mixed` |
| `architecture.consistency` | `consistency-ordering` | It is the consistency choice itself. | `strong-everywhere`, `strong-in-module-eventual-across`, `eventual-by-default` |
| `architecture.tenancy` | `security-authorization` | Isolation between tenants is an access boundary; `data-schema` is the alternative, since the choice shapes the schema. | `single-tenant`, `shared-schema`, `schema-per-tenant`, `database-per-tenant` |
| `architecture.repo-layout` | none | A change moves files, not behavior. | `monorepo`, `polyrepo`, `hybrid` |
| `architecture.deployment-units` | none | Deployment follows the module boundaries, which carry the category. | `single-unit`, `unit-per-module`, `unit-per-group-of-modules` |

## `domain`

| Node | Proposed category | Reason | Options |
|------|-------------------|--------|---------|
| `domain.approach` | none | A modeling style; its effects show in the nodes below it. The value is the approach of the core: per-part choices go in the decision. | `ddd`, `transaction-script`, `crud` |
| `domain.subdomains` | none | A classification, not a change of behavior. Open answer: the list of subdomains. | open |
| `domain.contexts` | `public-contracts` | The context map fixes the contracts between contexts. Open answer: the contexts and their relationships. | open |
| `domain.language` | none | Documentation. | `glossary-per-context`, `shared-glossary`, `none` |
| `domain.invariants` | `transaction-boundaries` | An invariant holds inside one transaction; moving it changes what is guaranteed. | `in-the-model`, `in-application-services`, `in-the-database` |

## `code`

| Node | Proposed category | Reason | Options |
|------|-------------------|--------|---------|
| `code.layering` | none | Code organization; verified by architecture tests, not by marking. | `clean`, `hexagonal`, `vertical-slice`, `layered` |
| `code.dependency-rule` | none | Code organization. | `architecture-tests`, `analyzers`, `review-only` |
| `code.application-layer` | `transaction-boundaries` | The question includes who owns the transaction. | `handlers-with-pipeline`, `application-services`, `controllers` |
| `code.solid` | none | Code quality. | `strict`, `pragmatic` |
| `code.cross-cutting` | none | Code organization; authorization itself is in `security.authorization`. | `pipeline`, `middleware`, `decorators`, `inline` |
| `code.conventions` | none | Style. | `platform-defaults`, `project-style-guide` |

## `tactical`

| Node | Proposed category | Reason | Options |
|------|-------------------|--------|---------|
| `tactical.aggregates` | `transaction-boundaries` | The aggregate is the transactional boundary. Open answer: the design of each aggregate. | open |
| `tactical.entities-values` | none | Modeling form. | `value-objects-and-typed-ids`, `value-objects-only`, `primitives` |
| `tactical.domain-events` | `consistency-ordering` | How events leave the module decides delivery and ordering. | `in-process`, `outbox`, `none` |
| `tactical.domain-services` | none | Modeling form. Open answer: a rule of thumb, not a choice. | open |
| `tactical.persistence` | `transaction-boundaries` | The unit of work sets what is saved together; `data-schema` is the alternative. | `repository-per-root`, `generic-repository`, `direct-data-access` |
| `tactical.read-side` | none | Reads do not change state; projections are eventually consistent, so `consistency-ordering` is an alternative. | `projections`, `direct-queries`, `through-the-model` |
| `tactical.concurrency` | `consistency-ordering` | Concurrency control decides which of two writes wins. | `optimistic`, `pessimistic`, `none` |
| `tactical.orm` | none | A tool choice; its schema effects fall under `tactical.database`. | `full-orm`, `micro-orm`, `raw-sql` |
| `tactical.database` | `data-schema` | The question includes migrations and who approves them. | `relational`, `document`, `mixed` |

## `integration`

| Node | Proposed category | Reason | Options |
|------|-------------------|--------|---------|
| `integration.api-style` | `public-contracts` | The style and error format are part of the public contract. | `rest`, `grpc`, `graphql`, `mixed` |
| `integration.contracts` | `public-contracts` | It is the contract choice itself. | `contract-first`, `code-first` |
| `integration.messaging` | `consistency-ordering` | Delivery and ordering guarantees. | `none`, `at-least-once`, `at-least-once-ordered` |
| `integration.idempotency` | `consistency-ordering` | Idempotency makes redelivery and reordering safe. | `idempotency-keys`, `natural-idempotency`, `inbox-deduplication` |
| `integration.external-systems` | none | Adapters isolate the outside; contracts of external systems are not ours to change. Open answer: the list of systems. | open |
| `integration.scheduling` | none | Runtime placement. | `in-process-scheduler`, `external-scheduler`, `workflow-engine`, `none` |
| `integration.broker` | none | A product choice; the guarantees are in `integration.messaging`. | `cloud-managed`, `self-hosted`, `none` |
| `integration.gateway` | none | A product choice; the exposed contract is in `integration.api-style`. | `none`, `api-gateway`, `backend-for-frontend` |

## `frontend`

| Node | Proposed category | Reason | Options |
|------|-------------------|--------|---------|
| `frontend.flows` | none | User experience. Open answer: the journeys. | open |
| `frontend.tokens` | none | Visual design. | `own-token-source`, `base-kit-theme` |
| `frontend.kit` | none | Visual design. | `own-kit`, `extended-base-kit`, `base-kit-as-is` |
| `frontend.composition` | none | Code organization. Open answer: the boundary between kit and application. | open |
| `frontend.accessibility` | none | A quality target, verified by checks. | `wcag-aa`, `wcag-a`, `best-effort` |
| `frontend.api-contract` | `public-contracts` | The contract shared with the backend. | `generated-from-schema`, `shared-types-package`, `hand-written` |
| `frontend.stack` | none | A tool choice. | `react`, `angular`, `vue`, `svelte`, `other` |

## `testing`

| Node | Proposed category | Reason | Options |
|------|-------------------|--------|---------|
| `testing.strategy` | none | Testing. | `pyramid`, `trophy`, `honeycomb` |
| `testing.architecture` | none | Testing. Open answer: the decisions that become tests. | open |
| `testing.unit` | none | Testing. | `class-as-unit`, `behavior-as-unit` |
| `testing.integration` | none | Testing. | `real-dependencies-in-containers`, `in-memory-substitutes`, `shared-environment` |
| `testing.end-to-end` | none | Testing. | `critical-flows-in-ci`, `critical-flows-in-staging`, `none` |
| `testing.data` | none | Testing. | `builders`, `fixtures`, `anonymized-copies` |
| `testing.tools` | none | A tool choice. Open answer: the libraries, which depend on the stack. | open |

## `platform`

| Node | Proposed category | Reason | Options |
|------|-------------------|--------|---------|
| `platform.branching` | none | Process. | `trunk-based`, `github-flow`, `gitflow` |
| `platform.pipeline` | none | Process. Open answer: the stages and blocking checks. | open |
| `platform.environments` | none | Process. | `dev-staging-production`, `dev-production`, `ephemeral-per-change` |
| `platform.configuration` | `security-authorization` | The question includes secrets and their rotation. | `secret-manager`, `environment-variables`, `configuration-service` |
| `platform.hosting` | none | Infrastructure. | `cloud-containers`, `cloud-functions`, `cloud-machines`, `on-premises` |
| `platform.iac` | none | A tool choice. | `terraform`, `bicep`, `pulumi`, `cloudformation`, `none` |
| `platform.ci-product` | none | A tool choice. | `github-actions`, `gitlab-ci`, `azure-pipelines`, `jenkins`, `other` |

## `security`

| Node | Proposed category | Reason | Options |
|------|-------------------|--------|---------|
| `security.authentication` | `security-authorization` | Who may enter. | `oidc`, `saml`, `own-credentials` |
| `security.authorization` | `security-authorization` | Who may do what. | `role-based`, `attribute-based`, `relationship-based` |
| `security.data-protection` | `security-authorization` | Personal data and encryption; `data-schema` is the alternative, for retention. Open answer: the data classes and their treatment. | open |
| `security.audit` | `security-authorization` | The trace of who did what. Open answer: what is traced and for how long. | open |
| `security.supply-chain` | none | Checked in CI, not by marking. | `sbom-and-scans`, `scans-only`, `none` |
| `security.identity-provider` | none | A product choice; the protocol is in `security.authentication`. | `cloud-managed`, `self-hosted`, `own-implementation` |

## `operations`

| Node | Proposed category | Reason | Options |
|------|-------------------|--------|---------|
| `operations.logging` | none | Operations. | `structured`, `plain-text` |
| `operations.metrics-tracing` | none | Operations. | `opentelemetry`, `vendor-agent`, `none` |
| `operations.performance` | none | A quality target. Open answer: the targets. | open |
| `operations.resilience` | none | Operations. | `library-policies`, `service-mesh`, `none` |
| `operations.data-lifecycle` | `data-schema` | Data migration and archiving change stored data. Open answer: backup, archiving and migration plans. | open |
| `operations.reporting` | none | Reads only. | `live-system`, `read-replica`, `data-warehouse` |
| `operations.observability-stack` | none | A product choice. | `cloud-native`, `self-hosted-open-source`, `saas-vendor` |
