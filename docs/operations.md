# Operations

## Local verification

Run the canonical commands in `README.md`. Migration validation uses a fresh isolated database, `PRAGMA quick_check`, `PRAGMA foreign_key_check`, and an upgrade/downgrade test. Keep active SQLite files on a local filesystem.

## Migration control

1. Stop application writers.
2. Verify a current encrypted backup and isolated restore.
3. Dry-run the revision against a de-identified staging copy.
4. Run `uv run alembic upgrade head` with an explicit database URL.
5. Verify revision, integrity, foreign keys, constraints, and application checks.
6. Resume writers only after the evidence gate passes.

## Observability

CLI results use versioned JSON on stdout. JSON logs use UTC timestamps, level, logger, message, and correlation ID on stderr. Private full answers, credentials, and scoring anchors are excluded from operational logs.

## Activation boundary

Phase 1 creates no gateway, cron, supervisor, production profile, or external delivery. Future activation requires staging evidence, explicit approval, a rollback plan, and post-change verification.
