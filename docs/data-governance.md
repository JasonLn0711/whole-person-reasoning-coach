# Data Governance

## Ownership and minimization

The application database is the learning-state system of record. Store only information required for learning continuity, assessment evidence, recovery, and audit. Credentials remain in profile environment or an external secret store and never enter Git, logs, content, or backups in plaintext.

## Integrity

All timestamps are stored as UTC; display and schedules default to `Asia/Taipei`. IDs use UUID-compatible values; curriculum identifiers remain stable and human-readable. Mutations are transactional, idempotent, and audited. Original answers and revisions are separate records.

## Retention

Raw answers and assessments remain until the user requests deletion. Operational logs retain 30 days, audit events at least 365 days, execution summaries 90 days, temporary prompt payloads no more than 24 hours, and encrypted backups follow daily 7 / weekly 4 / monthly 12 retention. A deletion request must enumerate database, export, and backup scope before execution.

## Access and promotion

Staging uses synthetic or de-identified data. Production migrations, restores, exports, deletion, and content promotion require explicit authorization, scoped evidence, and a tested rollback or recovery path.
