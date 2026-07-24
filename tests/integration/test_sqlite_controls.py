from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

import pytest
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from reasoning_coach.adapters.persistence.sqlite.engine import create_sqlite_engine
from reasoning_coach.adapters.persistence.sqlite.models import (
    AuditEventModel,
    Base,
    ContentVersionModel,
    LearnerModel,
    SessionAttemptModel,
    UTCDateTime,
    UUID7String,
)
from reasoning_coach.adapters.persistence.sqlite.repositories import SqliteSessionRepository
from reasoning_coach.domain.entities import SessionAttempt
from reasoning_coach.domain.value_objects import uuid7


def _seed(engine: object) -> tuple[str, str]:
    learner_id, content_id = str(uuid7()), str(uuid7())
    now = datetime.now(UTC)
    with engine.begin() as connection:  # type: ignore[union-attr]
        connection.execute(
            LearnerModel.__table__.insert(),
            {
                "learner_id": learner_id,
                "locale": "zh-TW",
                "timezone": "Asia/Taipei",
                "consent_json": "{}",
                "created_at": now,
            },
        )
        connection.execute(
            ContentVersionModel.__table__.insert(),
            {
                "content_version_id": content_id,
                "version": "v1",
                "content_hash": "a" * 64,
                "status": "approved",
                "created_at": now,
            },
        )
    return learner_id, content_id


def test_sqlite_identifier_adapter_rejects_non_uuid7() -> None:
    adapter = UUID7String()
    with pytest.raises(ValueError, match="UUIDv7"):
        adapter.process_bind_param("123e4567-e89b-42d3-a456-426614174000", None)


def test_sqlite_datetime_adapter_rejects_naive_and_restores_utc() -> None:
    adapter = UTCDateTime()
    with pytest.raises(ValueError, match="timezone-aware"):
        adapter.process_bind_param(datetime(2026, 1, 1), None)
    restored = adapter.process_result_value(datetime(2026, 1, 1), None)
    assert restored is not None
    assert restored.tzinfo is UTC


def test_sqlite_safety_pragmas_and_integrity(tmp_path: Path) -> None:
    engine = create_sqlite_engine(tmp_path / "coach.db")
    Base.metadata.create_all(engine)
    with engine.connect() as connection:
        assert connection.exec_driver_sql("PRAGMA journal_mode").scalar_one().lower() == "wal"
        assert connection.exec_driver_sql("PRAGMA foreign_keys").scalar_one() == 1
        assert connection.exec_driver_sql("PRAGMA busy_timeout").scalar_one() == 5000
        assert connection.exec_driver_sql("PRAGMA synchronous").scalar_one() == 2
        assert connection.exec_driver_sql("PRAGMA quick_check").scalar_one() == "ok"
        assert connection.exec_driver_sql("PRAGMA foreign_key_check").all() == []


def test_one_active_session_and_transaction_rollback(tmp_path: Path) -> None:
    engine = create_sqlite_engine(tmp_path / "coach.db")
    Base.metadata.create_all(engine)
    learner_id, content_id = _seed(engine)
    now = datetime.now(UTC)
    first = {
        "session_id": str(uuid7()),
        "learner_id": learner_id,
        "content_version_id": content_id,
        "attempt_no": 1,
        "status": "active",
        "idempotency_key": "request-one",
        "application_version": "app-v1",
        "curriculum_version": "curriculum-v1",
        "chapter_version": "chapter-v1",
        "item_version": "item-v1",
        "tutor_prompt_version": "prompt-v1",
        "rubric_version": "rubric-v1",
        "mastery_policy_version": "policy-v1",
        "model_version": "model-v1",
        "provider": "provider-v1",
        "temperature": 0.0,
        "structured_output_schema_version": "assessment-v1",
        "skill_bundle_hash": "a" * 64,
        "started_at": now,
    }
    second = {**first, "session_id": str(uuid7()), "idempotency_key": "request-two"}
    with engine.begin() as connection:
        connection.execute(SessionAttemptModel.__table__.insert(), first)
    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(SessionAttemptModel.__table__.insert(), second)
    with engine.connect() as connection:
        assert connection.execute(text("SELECT count(*) FROM session_attempts")).scalar_one() == 1


def test_session_repository_retries_return_original_and_audit_once(tmp_path: Path) -> None:
    engine = create_sqlite_engine(tmp_path / "coach.db")
    Base.metadata.create_all(engine)
    learner_id, content_id = _seed(engine)
    now = datetime(2026, 7, 24, tzinfo=UTC)
    attempt = SessionAttempt.create(
        learner_id=UUID(learner_id),
        content_version_id=UUID(content_id),
        application_version="app-v1",
        curriculum_version="curriculum-v1",
        chapter_version="chapter-v1",
        item_version="item-v1",
        tutor_prompt_version="prompt-v1",
        rubric_version="rubric-v1",
        mastery_policy_version="policy-v1",
        model_version="model-v1",
        provider="provider-v1",
        temperature=0.0,
        structured_output_schema_version="assessment-v1",
        skill_bundle_hash="a" * 64,
    )
    with Session(engine) as session, session.begin():
        repository = SqliteSessionRepository(session)
        created = repository.add(
            attempt,
            idempotency_key="session-request-0001",
            actor="integration-test",
            reason="verify idempotent audited creation",
            occurred_at=now,
        )
        retried = repository.add(
            attempt,
            idempotency_key="session-request-0001",
            actor="integration-test",
            reason="retry",
            occurred_at=now,
        )
        assert retried == created
        assert retried.tutor_prompt_version == "prompt-v1"
        with pytest.raises(ValueError, match="different request"):
            repository.add(
                replace(attempt, provider="provider-v2"),
                idempotency_key="session-request-0001",
                actor="integration-test",
                reason="conflicting retry",
                occurred_at=now,
            )
        assert session.scalar(select(func.count()).select_from(SessionAttemptModel)) == 1
        assert session.scalar(select(func.count()).select_from(AuditEventModel)) == 1


def test_audit_history_is_append_only_after_migration(tmp_path: Path) -> None:
    from alembic import command
    from alembic.config import Config

    database = tmp_path / "migrated.db"
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", f"sqlite:///{database}")
    command.upgrade(config, "head")
    engine = create_sqlite_engine(database)
    audit_id = str(uuid7())
    with engine.begin() as connection:
        connection.execute(
            AuditEventModel.__table__.insert(),
            {
                "audit_event_id": audit_id,
                "actor": "test",
                "action": "create",
                "aggregate_id": str(uuid7()),
                "reason": "contract test",
                "occurred_at": datetime.now(UTC),
            },
        )
    with (
        pytest.raises(IntegrityError, match="append-only"),
        engine.begin() as connection,
    ):
        connection.execute(
            text("UPDATE audit_events SET reason='changed' WHERE audit_event_id=:id"),
            {"id": audit_id},
        )
