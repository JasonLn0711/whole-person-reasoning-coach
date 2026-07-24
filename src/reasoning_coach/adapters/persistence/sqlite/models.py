from datetime import UTC, datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.types import TypeDecorator

from reasoning_coach.domain.value_objects import EntityId


class UUID7String(TypeDecorator[str]):
    """Validate canonical UUIDv7 identifiers at the persistence boundary."""

    impl = String(36)
    cache_ok = True

    def process_bind_param(self, value: str | None, dialect: Any) -> str | None:
        del dialect
        if value is None:
            return None
        return str(EntityId.parse(value).value)

    def process_result_value(self, value: str | None, dialect: Any) -> str | None:
        del dialect
        if value is None:
            return None
        return str(EntityId.parse(value).value)


class UTCDateTime(TypeDecorator[datetime]):
    """Persist UTC only and restore SQLite's discarded timezone marker."""

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Any) -> datetime | None:
        del dialect
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("database datetime must be timezone-aware")
        return value.astimezone(UTC)

    def process_result_value(self, value: datetime | None, dialect: Any) -> datetime | None:
        del dialect
        if value is None:
            return None
        return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


class Base(DeclarativeBase):
    pass


class LearnerModel(Base):
    __tablename__ = "learners"
    learner_id: Mapped[str] = mapped_column(UUID7String(), primary_key=True)
    locale: Mapped[str] = mapped_column(String(16), nullable=False, default="zh-TW")
    timezone: Mapped[str] = mapped_column(String(64), nullable=False, default="Asia/Taipei")
    consent_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)


class ContentVersionModel(Base):
    __tablename__ = "content_versions"
    content_version_id: Mapped[str] = mapped_column(UUID7String(), primary_key=True)
    version: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)


class SessionAttemptModel(Base):
    __tablename__ = "session_attempts"
    __table_args__ = (
        CheckConstraint(
            "status IN ('scheduled','started','active','paused','completed','assessed',"
            "'committed','abandoned','failed_recoverable','failed_fatal','incident')",
            name="ck_session_status",
        ),
        CheckConstraint(
            "length(skill_bundle_hash) = 64",
            name="ck_session_skill_bundle_hash_length",
        ),
        CheckConstraint(
            "temperature >= 0.0 AND temperature <= 2.0",
            name="ck_session_temperature",
        ),
        Index(
            "uq_one_active_session_per_learner",
            "learner_id",
            unique=True,
            sqlite_where=text(
                "status IN ('started','active','paused','completed','assessed',"
                "'failed_recoverable')"
            ),
        ),
    )
    session_id: Mapped[str] = mapped_column(UUID7String(), primary_key=True)
    learner_id: Mapped[str] = mapped_column(ForeignKey("learners.learner_id"), nullable=False)
    content_version_id: Mapped[str] = mapped_column(
        ForeignKey("content_versions.content_version_id"), nullable=False
    )
    attempt_no: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    idempotency_key: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    application_version: Mapped[str] = mapped_column(String(64), nullable=False)
    curriculum_version: Mapped[str] = mapped_column(String(64), nullable=False)
    chapter_version: Mapped[str] = mapped_column(String(64), nullable=False)
    item_version: Mapped[str] = mapped_column(String(64), nullable=False)
    tutor_prompt_version: Mapped[str] = mapped_column(String(64), nullable=False)
    rubric_version: Mapped[str] = mapped_column(String(64), nullable=False)
    mastery_policy_version: Mapped[str] = mapped_column(String(64), nullable=False)
    model_version: Mapped[str] = mapped_column(String(128), nullable=False)
    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    temperature: Mapped[float] = mapped_column(Float, nullable=False)
    structured_output_schema_version: Mapped[str] = mapped_column(String(64), nullable=False)
    skill_bundle_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(UTCDateTime())
    ended_at: Mapped[datetime | None] = mapped_column(UTCDateTime())


class TurnModel(Base):
    __tablename__ = "turns"
    __table_args__ = (UniqueConstraint("session_id", "turn_no", name="uq_turn_number"),)
    turn_id: Mapped[str] = mapped_column(UUID7String(), primary_key=True)
    session_id: Mapped[str] = mapped_column(
        ForeignKey("session_attempts.session_id"), nullable=False
    )
    turn_no: Mapped[int] = mapped_column(Integer, nullable=False)
    prompt_text: Mapped[str] = mapped_column(Text, nullable=False)
    answer_text: Mapped[str | None] = mapped_column(Text)
    confidence: Mapped[int | None] = mapped_column(Integer)
    correlation_id: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)


class AssessmentModel(Base):
    __tablename__ = "assessments"
    __table_args__ = (
        CheckConstraint(
            "status IN ('provisional','completed','invalid')", name="ck_assessment_status"
        ),
    )
    assessment_id: Mapped[str] = mapped_column(UUID7String(), primary_key=True)
    session_id: Mapped[str] = mapped_column(
        ForeignKey("session_attempts.session_id"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    scores_json: Mapped[str] = mapped_column(Text, nullable=False)
    evaluator_version: Mapped[str] = mapped_column(String(64), nullable=False)
    schema_version: Mapped[str] = mapped_column(String(16), nullable=False)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)


class AssessmentEvidenceModel(Base):
    __tablename__ = "assessment_evidence"
    evidence_id: Mapped[str] = mapped_column(UUID7String(), primary_key=True)
    assessment_id: Mapped[str] = mapped_column(
        ForeignKey("assessments.assessment_id"), nullable=False
    )
    turn_id: Mapped[str] = mapped_column(ForeignKey("turns.turn_id"), nullable=False)
    start_offset: Mapped[int] = mapped_column(Integer, nullable=False)
    end_offset: Mapped[int] = mapped_column(Integer, nullable=False)
    quote: Mapped[str] = mapped_column(Text, nullable=False)


class OutboxEventModel(Base):
    __tablename__ = "outbox_events"
    event_id: Mapped[str] = mapped_column(UUID7String(), primary_key=True)
    aggregate_id: Mapped[str] = mapped_column(UUID7String(), nullable=False)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    payload_json: Mapped[str] = mapped_column(Text, nullable=False)
    dedupe_key: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="pending")
    occurred_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    sent_at: Mapped[datetime | None] = mapped_column(UTCDateTime())


class AuditEventModel(Base):
    __tablename__ = "audit_events"
    audit_event_id: Mapped[str] = mapped_column(UUID7String(), primary_key=True)
    actor: Mapped[str] = mapped_column(String(100), nullable=False)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    aggregate_id: Mapped[str] = mapped_column(UUID7String(), nullable=False)
    before_hash: Mapped[str | None] = mapped_column(String(64))
    after_hash: Mapped[str | None] = mapped_column(String(64))
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)


class JobRunModel(Base):
    __tablename__ = "job_runs"
    __table_args__ = (UniqueConstraint("job_key", "scheduled_at", name="uq_job_schedule"),)
    job_run_id: Mapped[str] = mapped_column(UUID7String(), primary_key=True)
    job_key: Mapped[str] = mapped_column(String(160), nullable=False)
    scheduled_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    attempt_no: Mapped[int] = mapped_column(Integer, nullable=False)
    result_json: Mapped[str | None] = mapped_column(Text)


class BackupRecordModel(Base):
    __tablename__ = "backup_records"
    backup_id: Mapped[str] = mapped_column(UUID7String(), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    database_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    encrypted_path: Mapped[str] = mapped_column(Text, nullable=False)
    verification_status: Mapped[str] = mapped_column(String(24), nullable=False)
    metadata_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")


ALL_MODELS: tuple[type[Any], ...] = (
    LearnerModel,
    ContentVersionModel,
    SessionAttemptModel,
    TurnModel,
    AssessmentModel,
    AssessmentEvidenceModel,
    OutboxEventModel,
    AuditEventModel,
    JobRunModel,
    BackupRecordModel,
)
