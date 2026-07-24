# Architecture

## Capability

The Phase 1 modular monolith gives session and assessment work one atomic consistency boundary while keeping later adapters replaceable.

## Dependency rule

`adapters / CLI / Hermes → application → domain`. Application code may also depend on `ports`; adapters implement ports. Domain imports only the Python standard library and domain modules. Contract tests parse imports and block SQLAlchemy, Alembic, Typer, Hermes, filesystem, network, and model SDK dependencies from the domain.

## State ownership

Git owns versioned curriculum, prompts, rubrics, schemas, and desired Hermes manifests. SQLite owns learners, attempts, turns, assessments, evidence, audit events, outbox events, job runs, and backup records. Hermes memory and chat history are not learning state.

## Persistence controls

SQLite uses WAL, foreign keys, a 5-second busy timeout, and `synchronous=FULL`. A partial unique index permits at most one non-terminal interactive session per learner. `audit_events` and `assessment_evidence` are protected by append-only database triggers. Migrations are explicit Alembic revisions; production startup never runs them silently.

## Boundary contracts

Pydantic DTOs reject unknown fields and schema versions. JSON Schemas govern content documents. CLI stdout contains only versioned results; structured logs carry correlation IDs on stderr. Mutation DTOs require idempotency keys.

## Scope control

Phase 1 does not implement the A1-S1 teaching flow, evaluator/model calls, delivery, Hermes skills, cron activation, backups, or production promotion. Those capabilities activate only through their later phase gates.
