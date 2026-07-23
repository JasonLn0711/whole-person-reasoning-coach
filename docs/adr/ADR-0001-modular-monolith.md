# ADR-0001 — Modular Monolith

- Status: Accepted for Phase 0–2
- Date: 2026-07-24

## Context

The first release is single-user, low-throughput and consistency-sensitive. Distributed services would add failure, deployment and transaction surfaces without a measured scaling need.

## Decision

Use one Python application package with domain, application, ports and adapters boundaries; one primary relational database; thin CLI/Hermes adapters; and host processes only for reliability controls.

## Consequences

Operational complexity stays low. Architecture tests must prevent the monolith from becoming an unstructured dependency graph. Service extraction requires a later ADR backed by measured scaling, security or ownership needs.
