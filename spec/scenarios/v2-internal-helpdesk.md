---
id: v2-internal-helpdesk
variant: transaction-script-vertical-slice
repository: filierai-ref-slices
stack: [dotnet, react, typescript]
status: planned
taxonomy:
  architecture.style: monolith
  domain.approach: transaction-script
  code.layering: vertical-slice
  tactical: skipped
  persistence.data-access: direct-data-access
  integration.messaging: none
  frontend.stack: react
  frontend.api-contract: generated-from-schema
plugins: [eng-skills, ui-skills]
wave: 2
depends_on: []
---

# V2 · Internal help desk

## The case

Employees open support requests. An operator assigns them, works on them and closes them.

## The forces

Short, independent procedures, one per feature, with few rules, each of which concerns a single step. Many screens
with tables, filters and forms. A small team and a single release.

## The choice

A .NET backend in Transaction Script, organized by vertical slice, and a React and TypeScript single-page application
in the same repository, built on an adopted component library. The application's types are generated from the
OpenAPI contract.

## Why not the neighboring variants

Plain CRUD cannot carry the changes of state. A modular domain-driven design costs more than the rules require.
Horizontal layers would scatter every feature across four folders.

## When the variant would change

If rules appear that span several features, such as service levels or escalation, the core moves to a domain model.

## Use cases

- Opening a request, complete from the single-page application to the backend, in the first skeleton.
- Assigning a request, as an issue built later.
- Closing a request with an outcome, as an issue built later.
- Listing requests with filters, as an issue built later.

## What it proves

- Two stacks in the same repository.
- `ui-skills` with an adopted library, the composition path and the state matrix.
- The API skill of `eng-skills` as the source of the application's types.
- Organization by vertical slice.
