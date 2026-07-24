# Phase 1 Exit Report

- Date: 2026-07-24
- Repository: `/home/jnln3799/whole-person-reasoning-coach`
- Baseline: `9dd02d25875192682e5447d97917a97b52f2014c`
- Scope: repository, architecture boundaries, domain types/state machines, SQLite/Alembic baseline, schemas, CLI, observability, tests, and CI definition
- Runtime boundary: staging source only; no production profile, gateway, cron, delivery, or real learner state activated

## Capability established

Phase 1 provides a locked `uv` environment, inward-only modular-monolith boundaries, deterministic session/chapter state machines, RFC 9562 UUIDv7 entity IDs, UTC persistence controls, a stable frozen initial migration, five provenance-bearing JSON content schemas, strict Pydantic DTOs, exact assessment-evidence resolution, an always-versioned Typer JSON CLI, correlation-aware JSON logging, and local equivalents of every CI gate.

## Exit checklist

- [x] Repository skeleton, lockfile, CI workflow, documentation, and scoped context files exist.
- [x] Architecture tests reject outward domain/application imports.
- [x] Domain has no Hermes, SQLAlchemy, filesystem, network, model SDK, CLI, or implicit-clock dependency.
- [x] Score 0–4, confidence 0–100, timezone-aware UTC, UUIDv7, session state, chapter state, and 18/20-minute timebox contracts are tested.
- [x] Session attempts retain application, curriculum, chapter, item, tutor-prompt, rubric, mastery-policy, provider/model/temperature, structured-output-schema, and skill-bundle-hash provenance.
- [x] Session creation is idempotent, returns the original result on retry, and appends one audit record in the same caller-owned transaction.
- [x] Required ten application tables exist with WAL, foreign keys, 5-second busy timeout, `synchronous=FULL`, one-active-session uniqueness, append-only audit/evidence triggers, transaction rollback evidence, and migration-level UUIDv7/canonical UTC-text checks that protect raw SQLite writes.
- [x] Alembic revision `0001_phase1` is self-contained rather than importing live model metadata; fresh upgrade and downgrade/upgrade pass. A previous-version fixture is not applicable to the first revision; migration/model column parity is tested to prevent baseline drift.
- [x] Curriculum, chapter, item, assessment, and cron-manifest schemas are valid Draft 2020-12 schemas and require provenance.
- [x] Malformed content, unknown schema version, invalid score, unresolvable evidence, non-UUIDv7 entity IDs, and missing/short idempotency keys are rejected.
- [x] CLI stdout always contains a versioned JSON result; structured logs remain on stderr.
- [x] CI includes locked installation, lint, formatting, typing, unit/property/contract/integration/migration tests, content validation, repository secret/link scan, and dependency vulnerability audit.

## Observed verification

```text
uv sync --locked                                      PASS (59 resolved; 58 checked)
uv run ruff check .                                   PASS
uv run ruff format --check .                          PASS (59 files)
uv run mypy src                                       PASS (23 source files)
uv run pytest tests/unit tests/property tests/contract -q
                                                       PASS (19 tests)
uv run pytest tests/integration -q                    PASS (7 tests)
REASONING_COACH_DATABASE_URL=<isolated SQLite> uv run alembic upgrade head
uv run alembic downgrade base && uv run alembic upgrade head
                                                       PASS (0001_phase1)
uv run reasoning-coach content validate --all --json PASS (issue_count=0)
uv run pip-audit                                      PASS (no known vulnerabilities)
python3 scripts/validate_phase0.py                    PASS (117 files; 0 secret/archive/link findings)
git diff --check                                      PASS
PRAGMA quick_check                                    ok
PRAGMA foreign_key_check                              0 violations
application table count                               10 (+ alembic_version)
```

`pip-audit` correctly skipped the unpublished local project package itself while auditing installed third-party dependencies.

## Review closeout

The two-axis review findings closed before commit include mutable live-model migration coupling, missing chapter transitions, implicit domain clocks, missing domain/ORM/raw-database UUIDv7 enforcement, canonical UTC-text validation for raw SQLite writes, incomplete attempt reconstruction provenance, conflicting-request idempotency reuse, non-idempotent/unaudited session persistence, incomplete authoritative content contracts, missing content provenance, incomplete architecture import matching, missing CI secret scanning, non-versioned default CLI output, cross-field-unresolvable assessment evidence, and SQLite timezone-marker loss.

## Activation and rollback

The user authorized one scoped Phase 1 commit containing this report and the reviewed source tree. No remote exists and no push or hosted GitHub Actions run is part of this authorization. Rollback remains a normal Git revert of the Phase 1 commit; the ignored verification database under `var/` is not part of version control. Phase 2 and every production/Hermes activation remain separate gates.
