import hashlib
import json
from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from reasoning_coach.adapters.persistence.sqlite.models import (
    AuditEventModel,
    SessionAttemptModel,
)
from reasoning_coach.domain.entities import SessionAttempt, SessionStatus
from reasoning_coach.domain.value_objects import UtcDateTime, uuid7


class SqliteSessionRepository:
    """Session persistence primitive with one audited, idempotent mutation boundary."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(
        self,
        attempt: SessionAttempt,
        *,
        idempotency_key: str,
        actor: str,
        reason: str,
        occurred_at: datetime,
    ) -> SessionAttempt:
        if not idempotency_key.strip():
            raise ValueError("idempotency_key is required")
        if not actor.strip() or not reason.strip():
            raise ValueError("actor and reason are required for audited mutation")
        instant = UtcDateTime(occurred_at).value

        existing = self._session.scalar(
            select(SessionAttemptModel).where(
                SessionAttemptModel.idempotency_key == idempotency_key
            )
        )
        if existing is not None:
            self._assert_same_request(attempt, existing)
            return self._to_domain(existing)

        values = {
            "session_id": str(attempt.session_id),
            "learner_id": str(attempt.learner_id),
            "content_version_id": str(attempt.content_version_id),
            "status": attempt.status.value,
            "idempotency_key": idempotency_key,
            "application_version": attempt.application_version,
            "curriculum_version": attempt.curriculum_version,
            "chapter_version": attempt.chapter_version,
            "item_version": attempt.item_version,
            "tutor_prompt_version": attempt.tutor_prompt_version,
            "rubric_version": attempt.rubric_version,
            "mastery_policy_version": attempt.mastery_policy_version,
            "model_version": attempt.model_version,
            "provider": attempt.provider,
            "temperature": attempt.temperature,
            "structured_output_schema_version": attempt.structured_output_schema_version,
            "skill_bundle_hash": attempt.skill_bundle_hash,
            "started_at": attempt.started_at,
            "ended_at": attempt.ended_at,
        }
        inserted_id = self._session.scalar(
            sqlite_insert(SessionAttemptModel)
            .values(**values)
            .on_conflict_do_nothing(index_elements=["idempotency_key"])
            .returning(SessionAttemptModel.session_id)
        )
        if inserted_id is None:
            concurrent_existing = self._session.scalar(
                select(SessionAttemptModel).where(
                    SessionAttemptModel.idempotency_key == idempotency_key
                )
            )
            if concurrent_existing is None:
                raise RuntimeError("idempotent insert produced no retrievable result")
            self._assert_same_request(attempt, concurrent_existing)
            return self._to_domain(concurrent_existing)

        canonical = json.dumps(
            {
                "session_id": values["session_id"],
                "learner_id": values["learner_id"],
                "content_version_id": values["content_version_id"],
                "status": values["status"],
                "application_version": values["application_version"],
                "curriculum_version": values["curriculum_version"],
                "chapter_version": values["chapter_version"],
                "item_version": values["item_version"],
                "tutor_prompt_version": values["tutor_prompt_version"],
                "rubric_version": values["rubric_version"],
                "mastery_policy_version": values["mastery_policy_version"],
                "model_version": values["model_version"],
                "provider": values["provider"],
                "temperature": values["temperature"],
                "structured_output_schema_version": values["structured_output_schema_version"],
                "skill_bundle_hash": values["skill_bundle_hash"],
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        self._session.add(
            AuditEventModel(
                audit_event_id=str(uuid7()),
                actor=actor,
                action="session_attempt.add",
                aggregate_id=str(attempt.session_id),
                before_hash=None,
                after_hash=hashlib.sha256(canonical.encode()).hexdigest(),
                reason=reason,
                occurred_at=instant,
            )
        )
        self._session.flush()
        return attempt

    def get(self, session_id: UUID) -> SessionAttempt | None:
        row = self._session.scalar(
            select(SessionAttemptModel).where(SessionAttemptModel.session_id == str(session_id))
        )
        return None if row is None else self._to_domain(row)

    @staticmethod
    def _assert_same_request(attempt: SessionAttempt, row: SessionAttemptModel) -> None:
        incoming = (
            str(attempt.session_id),
            str(attempt.learner_id),
            str(attempt.content_version_id),
            attempt.status.value,
            attempt.application_version,
            attempt.curriculum_version,
            attempt.chapter_version,
            attempt.item_version,
            attempt.tutor_prompt_version,
            attempt.rubric_version,
            attempt.mastery_policy_version,
            attempt.model_version,
            attempt.provider,
            attempt.temperature,
            attempt.structured_output_schema_version,
            attempt.skill_bundle_hash,
            attempt.started_at,
            attempt.ended_at,
        )
        persisted = (
            row.session_id,
            row.learner_id,
            row.content_version_id,
            row.status,
            row.application_version,
            row.curriculum_version,
            row.chapter_version,
            row.item_version,
            row.tutor_prompt_version,
            row.rubric_version,
            row.mastery_policy_version,
            row.model_version,
            row.provider,
            row.temperature,
            row.structured_output_schema_version,
            row.skill_bundle_hash,
            row.started_at,
            row.ended_at,
        )
        if incoming != persisted:
            raise ValueError("idempotency key is already bound to a different request")

    @staticmethod
    def _to_domain(row: SessionAttemptModel) -> SessionAttempt:
        return SessionAttempt(
            session_id=UUID(row.session_id),
            learner_id=UUID(row.learner_id),
            content_version_id=UUID(row.content_version_id),
            status=SessionStatus(row.status),
            application_version=row.application_version,
            curriculum_version=row.curriculum_version,
            chapter_version=row.chapter_version,
            item_version=row.item_version,
            tutor_prompt_version=row.tutor_prompt_version,
            rubric_version=row.rubric_version,
            mastery_policy_version=row.mastery_policy_version,
            model_version=row.model_version,
            provider=row.provider,
            temperature=row.temperature,
            structured_output_schema_version=row.structured_output_schema_version,
            skill_bundle_hash=row.skill_bundle_hash,
            started_at=row.started_at,
            ended_at=row.ended_at,
        )
