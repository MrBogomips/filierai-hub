---
id: v6-purchase-requests
variant: enterprise-brownfield
repository: filierai-ref-brownfield
stack: [java, spring-boot]
status: planned
taxonomy:
  architecture.style: monolith
  domain.approach: transaction-script
  code.layering: layered
  tactical: skipped
  persistence.orm: full-orm
  integration.messaging: none
  frontend: none
plugins: [eng-skills]
wave: 3
depends_on: []
---

# V6 · Purchase requests with approvals

## The case

A company handles purchase requests: an employee asks, the manager and then the purchasing office approve according
to amount thresholds, and the order goes to the supplier. The system has been running for a few years.

## The forces

The code exists, works and is in production. It is written the way company code often is, without FilierAI and
without explicit rules: the domain approach is implicit and the layering is not respected. It cannot be rewritten,
but it can stop getting worse. Several teams have worked on it.

## The choice

Java with Spring Boot, layered, with JPA, as it is. FilierAI is installed on it as on a real project: a survey of the
code, a register of deviations, and ratchet checks that freeze what exists and block anything new.

## Why not the neighboring variants

It is the only case that does not start from a blank page. It is not another case degraded on purpose with seeded
violations, so its defects resemble real ones.

## When the variant would change

When the frozen deviations drop to zero, it becomes a reference for its variant.

## Use cases

- Submitting a request.
- Approval by thresholds.
- Ordering from the supplier.
- Searching requests.

All of them are written before FilierAI is installed.

## What it proves

- The brownfield setup and the second example of the Quickstart.
- The survey on code that nobody prepared for it.
- How many deviations the survey finds and how many it invents: the known deviations are listed in a file that the
  survey does not read.
