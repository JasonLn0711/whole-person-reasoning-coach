# ADR-0002 — Application-Owned Learning State

- Status: Accepted for Phase 0–2
- Date: 2026-07-24

## Decision

Course progress, answers, assessments, mastery, review assignments, predictions, decisions, outbox, jobs and audit history live in the Reasoning Coach database. Hermes memory stores only explicitly approved stable preferences.

## Consequences

State becomes transactional, auditable, backupable and independent of chat history. Hermes skills and cron require a stable versioned CLI and may not access the database directly.
