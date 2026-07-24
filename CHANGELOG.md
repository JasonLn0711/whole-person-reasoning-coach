# Changelog

All notable changes are documented here.

## [Unreleased]

### Added

- Phase 1 modular-monolith package and dependency boundaries.
- Pure session lifecycle, bounded values, and timebox policies.
- SQLite WAL schema with Alembic migration, integrity controls, one-active-session constraint, append-only history, outbox, audit, job, and backup records.
- Versioned Pydantic DTOs and JSON content schemas.
- Stable Typer JSON validation CLI, correlation-aware structured logging, tests, lint/type gates, dependency audit, and CI baseline.
