"""Initial application-owned schema.

Revision ID: 0001_phase1
Revises:
Create Date: 2026-07-24
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_phase1"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_SCHEMA = sa.MetaData()


def _uuid7(column: str) -> str:
    return (
        f"length({column}) = 36 AND lower({column}) = {column} "
        f"AND substr({column}, 9, 1) = '-' AND substr({column}, 14, 1) = '-' "
        f"AND substr({column}, 15, 1) = '7' AND substr({column}, 19, 1) = '-' "
        f"AND substr({column}, 20, 1) IN ('8','9','a','b') "
        f"AND substr({column}, 24, 1) = '-' "
        f"AND replace({column}, '-', '') NOT GLOB '*[^0-9a-f]*'"
    )


def _utc_text(column: str, *, nullable: bool = False) -> str:
    canonical = (
        f"typeof({column}) = 'text' AND length({column}) = 26 "
        f"AND {column} GLOB '????-??-?? ??:??:??.??????' "
        f"AND datetime({column}) IS NOT NULL"
    )
    return f"{column} IS NULL OR ({canonical})" if nullable else canonical


sa.Table(
    "learners",
    _SCHEMA,
    sa.Column("learner_id", sa.String(36), primary_key=True),
    sa.Column("locale", sa.String(16), nullable=False),
    sa.Column("timezone", sa.String(64), nullable=False),
    sa.Column("consent_json", sa.Text(), nullable=False),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    sa.CheckConstraint(_uuid7("learner_id"), name="ck_learner_id_uuid7"),
    sa.CheckConstraint(_utc_text("created_at"), name="ck_learner_created_at_utc"),
)
sa.Table(
    "content_versions",
    _SCHEMA,
    sa.Column("content_version_id", sa.String(36), primary_key=True),
    sa.Column("version", sa.String(64), nullable=False, unique=True),
    sa.Column("content_hash", sa.String(64), nullable=False),
    sa.Column("status", sa.String(24), nullable=False),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    sa.CheckConstraint(_uuid7("content_version_id"), name="ck_content_version_id_uuid7"),
    sa.CheckConstraint(_utc_text("created_at"), name="ck_content_created_at_utc"),
)
session_attempts = sa.Table(
    "session_attempts",
    _SCHEMA,
    sa.Column("session_id", sa.String(36), primary_key=True),
    sa.Column("learner_id", sa.String(36), sa.ForeignKey("learners.learner_id"), nullable=False),
    sa.Column(
        "content_version_id",
        sa.String(36),
        sa.ForeignKey("content_versions.content_version_id"),
        nullable=False,
    ),
    sa.Column("attempt_no", sa.Integer(), nullable=False),
    sa.Column("status", sa.String(24), nullable=False),
    sa.Column("idempotency_key", sa.String(200), nullable=False, unique=True),
    sa.Column("application_version", sa.String(64), nullable=False),
    sa.Column("curriculum_version", sa.String(64), nullable=False),
    sa.Column("chapter_version", sa.String(64), nullable=False),
    sa.Column("item_version", sa.String(64), nullable=False),
    sa.Column("tutor_prompt_version", sa.String(64), nullable=False),
    sa.Column("rubric_version", sa.String(64), nullable=False),
    sa.Column("mastery_policy_version", sa.String(64), nullable=False),
    sa.Column("model_version", sa.String(128), nullable=False),
    sa.Column("provider", sa.String(64), nullable=False),
    sa.Column("temperature", sa.Float(), nullable=False),
    sa.Column("structured_output_schema_version", sa.String(64), nullable=False),
    sa.Column("skill_bundle_hash", sa.String(64), nullable=False),
    sa.Column("started_at", sa.DateTime(timezone=True)),
    sa.Column("ended_at", sa.DateTime(timezone=True)),
    sa.CheckConstraint(_uuid7("session_id"), name="ck_session_id_uuid7"),
    sa.CheckConstraint(_uuid7("learner_id"), name="ck_session_learner_id_uuid7"),
    sa.CheckConstraint(
        _uuid7("content_version_id"), name="ck_session_content_version_id_uuid7"
    ),
    sa.CheckConstraint(_utc_text("started_at", nullable=True), name="ck_session_started_at_utc"),
    sa.CheckConstraint(_utc_text("ended_at", nullable=True), name="ck_session_ended_at_utc"),
    sa.CheckConstraint(
        "status IN ('scheduled','started','active','paused','completed','assessed',"
        "'committed','abandoned','failed_recoverable','failed_fatal','incident')",
        name="ck_session_status",
    ),
    sa.CheckConstraint(
        "length(skill_bundle_hash) = 64 "
        "AND lower(skill_bundle_hash) = skill_bundle_hash "
        "AND skill_bundle_hash NOT GLOB '*[^0-9a-f]*'",
        name="ck_session_skill_bundle_hash_length",
    ),
    sa.CheckConstraint(
        "temperature >= 0.0 AND temperature <= 2.0",
        name="ck_session_temperature",
    ),
)
sa.Index(
    "uq_one_active_session_per_learner",
    session_attempts.c.learner_id,
    unique=True,
    sqlite_where=sa.text(
        "status IN ('started','active','paused','completed','assessed','failed_recoverable')"
    ),
)
turns = sa.Table(
    "turns",
    _SCHEMA,
    sa.Column("turn_id", sa.String(36), primary_key=True),
    sa.Column(
        "session_id",
        sa.String(36),
        sa.ForeignKey("session_attempts.session_id"),
        nullable=False,
    ),
    sa.Column("turn_no", sa.Integer(), nullable=False),
    sa.Column("prompt_text", sa.Text(), nullable=False),
    sa.Column("answer_text", sa.Text()),
    sa.Column("confidence", sa.Integer()),
    sa.Column("correlation_id", sa.String(64), nullable=False),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    sa.UniqueConstraint("session_id", "turn_no", name="uq_turn_number"),
    sa.CheckConstraint(_uuid7("turn_id"), name="ck_turn_id_uuid7"),
    sa.CheckConstraint(_uuid7("session_id"), name="ck_turn_session_id_uuid7"),
    sa.CheckConstraint(_utc_text("created_at"), name="ck_turn_created_at_utc"),
)
assessments = sa.Table(
    "assessments",
    _SCHEMA,
    sa.Column("assessment_id", sa.String(36), primary_key=True),
    sa.Column(
        "session_id",
        sa.String(36),
        sa.ForeignKey("session_attempts.session_id"),
        nullable=False,
    ),
    sa.Column("status", sa.String(24), nullable=False),
    sa.Column("scores_json", sa.Text(), nullable=False),
    sa.Column("evaluator_version", sa.String(64), nullable=False),
    sa.Column("schema_version", sa.String(16), nullable=False),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    sa.CheckConstraint(_uuid7("assessment_id"), name="ck_assessment_id_uuid7"),
    sa.CheckConstraint(_uuid7("session_id"), name="ck_assessment_session_id_uuid7"),
    sa.CheckConstraint(_utc_text("created_at"), name="ck_assessment_created_at_utc"),
    sa.CheckConstraint(
        "status IN ('provisional','completed','invalid')", name="ck_assessment_status"
    ),
)
sa.Table(
    "assessment_evidence",
    _SCHEMA,
    sa.Column("evidence_id", sa.String(36), primary_key=True),
    sa.Column(
        "assessment_id",
        sa.String(36),
        sa.ForeignKey("assessments.assessment_id"),
        nullable=False,
    ),
    sa.Column("turn_id", sa.String(36), sa.ForeignKey("turns.turn_id"), nullable=False),
    sa.Column("start_offset", sa.Integer(), nullable=False),
    sa.Column("end_offset", sa.Integer(), nullable=False),
    sa.Column("quote", sa.Text(), nullable=False),
    sa.CheckConstraint(_uuid7("evidence_id"), name="ck_evidence_id_uuid7"),
    sa.CheckConstraint(_uuid7("assessment_id"), name="ck_evidence_assessment_id_uuid7"),
    sa.CheckConstraint(_uuid7("turn_id"), name="ck_evidence_turn_id_uuid7"),
)
sa.Table(
    "outbox_events",
    _SCHEMA,
    sa.Column("event_id", sa.String(36), primary_key=True),
    sa.Column("aggregate_id", sa.String(36), nullable=False),
    sa.Column("event_type", sa.String(100), nullable=False),
    sa.Column("payload_json", sa.Text(), nullable=False),
    sa.Column("dedupe_key", sa.String(200), nullable=False, unique=True),
    sa.Column("status", sa.String(24), nullable=False),
    sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("sent_at", sa.DateTime(timezone=True)),
    sa.CheckConstraint(_uuid7("event_id"), name="ck_outbox_event_id_uuid7"),
    sa.CheckConstraint(_uuid7("aggregate_id"), name="ck_outbox_aggregate_id_uuid7"),
    sa.CheckConstraint(_utc_text("occurred_at"), name="ck_outbox_occurred_at_utc"),
    sa.CheckConstraint(_utc_text("sent_at", nullable=True), name="ck_outbox_sent_at_utc"),
)
sa.Table(
    "audit_events",
    _SCHEMA,
    sa.Column("audit_event_id", sa.String(36), primary_key=True),
    sa.Column("actor", sa.String(100), nullable=False),
    sa.Column("action", sa.String(100), nullable=False),
    sa.Column("aggregate_id", sa.String(36), nullable=False),
    sa.Column("before_hash", sa.String(64)),
    sa.Column("after_hash", sa.String(64)),
    sa.Column("reason", sa.Text(), nullable=False),
    sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
    sa.CheckConstraint(_uuid7("audit_event_id"), name="ck_audit_event_id_uuid7"),
    sa.CheckConstraint(_uuid7("aggregate_id"), name="ck_audit_aggregate_id_uuid7"),
    sa.CheckConstraint(_utc_text("occurred_at"), name="ck_audit_occurred_at_utc"),
)
sa.Table(
    "job_runs",
    _SCHEMA,
    sa.Column("job_run_id", sa.String(36), primary_key=True),
    sa.Column("job_key", sa.String(160), nullable=False),
    sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("status", sa.String(24), nullable=False),
    sa.Column("attempt_no", sa.Integer(), nullable=False),
    sa.Column("result_json", sa.Text()),
    sa.UniqueConstraint("job_key", "scheduled_at", name="uq_job_schedule"),
    sa.CheckConstraint(_uuid7("job_run_id"), name="ck_job_run_id_uuid7"),
    sa.CheckConstraint(_utc_text("scheduled_at"), name="ck_job_scheduled_at_utc"),
)
sa.Table(
    "backup_records",
    _SCHEMA,
    sa.Column("backup_id", sa.String(36), primary_key=True),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("database_hash", sa.String(64), nullable=False),
    sa.Column("encrypted_path", sa.Text(), nullable=False),
    sa.Column("verification_status", sa.String(24), nullable=False),
    sa.Column("metadata_json", sa.Text(), nullable=False),
    sa.CheckConstraint(_uuid7("backup_id"), name="ck_backup_id_uuid7"),
    sa.CheckConstraint(_utc_text("created_at"), name="ck_backup_created_at_utc"),
)

_APPEND_ONLY_TABLES = ("audit_events", "assessment_evidence")


def upgrade() -> None:
    bind = op.get_bind()
    _SCHEMA.create_all(bind=bind)
    for table in _APPEND_ONLY_TABLES:
        op.execute(
            f"CREATE TRIGGER {table}_no_update BEFORE UPDATE ON {table} "
            "BEGIN SELECT RAISE(ABORT, 'append-only table'); END"
        )
        op.execute(
            f"CREATE TRIGGER {table}_no_delete BEFORE DELETE ON {table} "
            "BEGIN SELECT RAISE(ABORT, 'append-only table'); END"
        )


def downgrade() -> None:
    bind = op.get_bind()
    for table in _APPEND_ONLY_TABLES:
        op.execute(f"DROP TRIGGER IF EXISTS {table}_no_update")
        op.execute(f"DROP TRIGGER IF EXISTS {table}_no_delete")
    _SCHEMA.drop_all(bind=bind)
