---
id: v1-lab-equipment-register
variant: layered-crud-backend
repository: filierai-ref-crud
stack: [dotnet]
status: building
taxonomy:
  architecture.style: monolith
  domain.approach: crud
  code.layering: layered
  tactical: skipped
  persistence.data-access: direct-data-access
  integration.messaging: none
  frontend: none
plugins: [eng-skills, sec-skills, ops-skills]
wave: 1
depends_on: []
---

# V1 · Laboratory equipment register

## The case

A laboratory keeps the list of its instruments, of the sites where they are located and of their scheduled
maintenance. Users create, correct, search and export records.

## The forces

There are no rules beyond field validation and the constraints between tables. One team builds it, few people use
it, and it has no user interface of its own: other systems call it.

## The choice

A layered CRUD backend with a REST API and direct data access.

## Why not the neighboring variants

Domain-driven design would add aggregates with no invariants to protect. Modules would separate parts that have no
boundaries between them.

## When the variant would change

If maintenance gains rules, such as deadlines that block the use of an instrument or authorizations, that part moves
to Transaction Script or to a domain model.

## Use cases

- Managing instruments.
- Managing maintenance.
- Searching with filters and pagination.

## What it proves

- Taxonomy branches that are skipped, with the reason recorded.
- The minimal setup of a project.
- That the suite does not impose domain-driven design.
- The clean architecture rules applied without a domain model.
