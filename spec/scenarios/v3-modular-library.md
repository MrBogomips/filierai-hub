---
id: v3-modular-library
variant: modular-monolith-ddd
repository: filierai-ref-modular
stack: [java, spring-boot, spring-modulith]
status: planned
taxonomy:
  architecture.style: modular-monolith
  domain.approach: ddd
  code.layering: clean
  tactical: complete
  persistence.data-access: repository-per-root
  integration.messaging: none
  integration.api-style: rest
  frontend: later
plugins: [eng-skills, sec-skills, ui-skills]
wave: 2
depends_on: []
---

# V3 · Library lending

## The case

A library lends copies to its members, with renewals, reservations and penalties for late returns.

## The forces

Rules that must always hold: a limit on loans, no renewal when a copy is reserved, a member blocked while penalties
are open. Several contexts with different languages: lending, catalog and members. One team and a single release.

## The choice

A modular monolith in Java with Spring Boot and Spring Modulith: domain-driven design, one repository per aggregate,
one transaction per command, CQRS, domain events between modules published in process by Spring Modulith, typed
identifiers in the core domain only, and a REST API. The user interface comes later, with its own kit.

## Why not the neighboring variants

Transaction Script would scatter the same rules across several procedures. Microservices would add a network and
eventual consistency with no team or load that calls for them.

## When the variant would change

If one context takes on a release pace or a load of its own, that module leaves as a service.

## Use cases

- Lending a copy, complete, in the first skeleton.
- Renewing a loan, as an issue built later.
- Returning a copy with a penalty, as an issue built later.
- Reserving a copy, as an issue built later.
- The catalog as a supporting module, as an issue built later.
- A read view, as an issue built later.

## What it proves

- `eng-skills` and `sec-skills` on Java, with Maven or Gradle.
- Module boundaries verified by Spring Modulith.
- The whole tactical branch.
- The scope of a rule: typed identifiers in the core domain only.
- Architecture tests.
- Later, `ui-skills` with its own kit and the component path.
