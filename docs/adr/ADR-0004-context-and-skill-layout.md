# ADR-0004 — Context and Skill Layout

- Status: Accepted for current Hermes runtime
- Date: 2026-07-24

## Context

Hermes Agent `0.19.0` loads the first matching context file and treats
`AGENTS.md` as cwd-only. It does not progressively merge nested `AGENTS.md`
files. `skills.external_dirs` is supported and autonomous skill lifecycle treats
external directories as read-only.

## Decision

Keep one concise root `AGENTS.md` for invariant repository rules. Use explicit
existing workdirs for sessions and cron, focused thin skills for procedures, and
versioned docs/ADRs for durable detail. During development, expose repo-owned
skills through an external directory; production receives only reviewed,
approved-hash copies.

## Consequences

Context behavior matches the installed runtime and avoids hidden inheritance.
Subtree rules do not activate automatically; every job and operator command must
name the intended workdir or skill explicitly.