# ADR-0003 — Three Scheduler Boundaries

- Status: Accepted for Phase 0–2
- Date: 2026-07-24

## Decision

1. Application policy calculates education due state and notification intent.
2. Hermes cron wakes a small number of aggregate jobs and produces language only when needed.
3. Host systemd/supervisor owns gateway liveness, database backup/integrity, disk checks, restore drills and log rotation.

## Consequences

The design avoids one-item-one-cron explosion and the gateway self-monitoring blind spot. Cross-layer reconciliation and stable idempotency keys are required.
