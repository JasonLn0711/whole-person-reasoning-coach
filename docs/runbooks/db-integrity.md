# Database Integrity Runbook v0

No Reasoning Coach database exists in Phase 0. This runbook becomes executable
when Phase 1 creates the schema.

## Required checks

1. Open a read-only connection to the exact database path.
2. Run `PRAGMA integrity_check` and require exactly `ok`.
3. Verify foreign keys, one-active-session, immutable assessment-version links,
   event-chain continuity, outbox uniqueness and required curriculum hashes.
4. Record DB schema version, app commit and timestamp without private answers.
5. On failure, stop mutating jobs, preserve DB/WAL/SHM, create a consistent
   encrypted snapshot and restore to a new isolated path.

Repair-in-place requires a separate reviewed plan. Never delete WAL/SHM or run a
write pragma as a diagnostic shortcut.