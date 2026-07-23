# Backup and Isolated Restore Runbook v0

## Trigger

Before profile/config/cron/skill promotion, migration, bulk mutation, restore cutover, or production release.

## Baseline evidence

- Archive: `reasoning-coach-baseline-20260724T002806+0800.tar.zst.enc`
- SHA-256: `3454d6743ef807243322e44f7b96331126981546a0eae9529e854eb652f8c27a`
- Location: owner-only local Hermes backup directory; intentionally outside Git
- Encryption roundtrip: passed
- SQLite snapshots: 15 integrity checks passed
- Isolated restore: 4 required recovery surfaces and 15 restored SQLite databases passed
- Plaintext cleanup: completed
- External upload: false

## Procedure

1. State RPO/RTO, data classes, backup target and key custodian.
2. Stop only the writes required for a consistent boundary; prefer SQLite online backup.
3. Snapshot source data and immutable version locators.
4. Encrypt before durable storage; never commit or upload plaintext.
5. Record archive size and SHA-256 without printing key material.
6. Decrypt to an owner-only temporary isolated directory.
7. Verify compression/tar integrity and safe extraction.
8. Open every SQLite file read-only and run `PRAGMA integrity_check` plus application invariants when available.
9. Verify required config/content/version/manifest surfaces.
10. Start staging read-only smoke test when the application exists.
11. Record observed RTO and differences.
12. Remove temporary plaintext; preserve encrypted archive, metadata and privacy-safe report.

## Prohibitions

- Do not restore into the live profile or production DB without a separate cutover confirmation.
- Do not use a file's existence as restore proof.
- Do not print or commit credentials, keys, raw private answers or route IDs.
- Do not delete old recovery assets unless retention scope is explicitly approved.

## Rollback

An isolated drill makes no live mutation. A real restore cutover must retain the old DB/WAL/SHM and config, restore to a new path, validate, then switch only after human approval.
