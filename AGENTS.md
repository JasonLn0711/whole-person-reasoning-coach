# Whole-Person Reasoning Coach — Agent Rules

## Mission

Build and operate a stable, output-first, evidence-tracked reasoning curriculum. Stability, data integrity, privacy, recoverability, and auditability outrank feature speed or autonomy.

## Read First

- `docs/HERMES_GOAL_PROMPT.md`
- `docs/IMPLEMENTATION_PLAN.md`
- `docs/compatibility-matrix.md`
- relevant `docs/adr/`

## Hard Invariants

1. The application database is the source of truth for learning state.
2. LLM output is untrusted and cannot directly change mastery.
3. One learner has at most one active interactive session.
4. Every mutation is transactional, idempotent, and audited.
5. Skills and cron call the documented CLI; they never edit the database directly.
6. Curriculum is versioned data, not one skill per chapter.
7. Production skills, content, cron, migrations, and config require staging evidence and human approval.
8. Never expose secrets or private full answers in Git, logs, prompts, reports, or unencrypted backups.
9. Do not auto-update Hermes or dependencies in production.
10. Do not enable production cron until acceptance checks pass.
11. Do not modify Hermes internal stores directly.
12. Do not bulk-generate A–L content before the `A1-S1` vertical slice passes.

## Architecture

Dependencies point inward: `adapters/cli/hermes -> application -> domain`. Domain imports no Hermes, SQLAlchemy, filesystem, network, LLM SDK, or CLI.

## Context Control

Hermes v0.19.0 loads `AGENTS.md` from the exact cwd only. Do not assume nested progressive loading. Jobs and sessions must use an explicit existing workdir. Subtree-specific procedures belong in focused skills or explicitly selected workdirs.

## Validation

Run the documented lint, type, unit, property, contract, content, prompt-regression, integration, migration, backup, and restore checks appropriate to each change. Never claim completion without observed command results.

## Production Safety

Before migration, restore cutover, bulk update, skill promotion, cron enablement, publication, or deletion: show scope, backup evidence, rollback, and obtain the required approval.
