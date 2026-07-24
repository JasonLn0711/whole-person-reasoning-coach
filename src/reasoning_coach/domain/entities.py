from dataclasses import dataclass, replace
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from reasoning_coach.domain.exceptions import InvalidStateTransition
from reasoning_coach.domain.value_objects import EntityId, UtcDateTime, uuid7


class SessionStatus(StrEnum):
    SCHEDULED = "scheduled"
    STARTED = "started"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ASSESSED = "assessed"
    COMMITTED = "committed"
    ABANDONED = "abandoned"
    FAILED_RECOVERABLE = "failed_recoverable"
    FAILED_FATAL = "failed_fatal"
    INCIDENT = "incident"


SESSION_TRANSITIONS: dict[SessionStatus, frozenset[SessionStatus]] = {
    SessionStatus.SCHEDULED: frozenset({SessionStatus.STARTED}),
    SessionStatus.STARTED: frozenset({SessionStatus.ACTIVE}),
    SessionStatus.ACTIVE: frozenset(
        {
            SessionStatus.PAUSED,
            SessionStatus.COMPLETED,
            SessionStatus.ABANDONED,
            SessionStatus.FAILED_RECOVERABLE,
            SessionStatus.FAILED_FATAL,
        }
    ),
    SessionStatus.PAUSED: frozenset({SessionStatus.ACTIVE}),
    SessionStatus.COMPLETED: frozenset({SessionStatus.ASSESSED}),
    SessionStatus.ASSESSED: frozenset({SessionStatus.COMMITTED}),
    SessionStatus.FAILED_RECOVERABLE: frozenset({SessionStatus.PAUSED}),
    SessionStatus.FAILED_FATAL: frozenset({SessionStatus.INCIDENT}),
    SessionStatus.COMMITTED: frozenset(),
    SessionStatus.ABANDONED: frozenset(),
    SessionStatus.INCIDENT: frozenset(),
}


class ChapterStatus(StrEnum):
    LOCKED = "locked"
    ELIGIBLE = "eligible"
    IN_PROGRESS = "in_progress"
    REMEDIATION = "remediation"
    PROVISIONAL_PASS = "provisional_pass"
    PAUSED = "paused"
    MASTERED_M4 = "mastered_m4"
    MASTERED_M5 = "mastered_m5"
    REVIEW_DUE = "review_due"


class AssessmentStatus(StrEnum):
    PROVISIONAL = "provisional"
    COMPLETED = "completed"
    INVALID = "invalid"


CHAPTER_TRANSITIONS: dict[ChapterStatus, frozenset[ChapterStatus]] = {
    ChapterStatus.LOCKED: frozenset({ChapterStatus.ELIGIBLE}),
    ChapterStatus.ELIGIBLE: frozenset({ChapterStatus.IN_PROGRESS}),
    ChapterStatus.IN_PROGRESS: frozenset(
        {ChapterStatus.REMEDIATION, ChapterStatus.PROVISIONAL_PASS, ChapterStatus.PAUSED}
    ),
    ChapterStatus.REMEDIATION: frozenset({ChapterStatus.IN_PROGRESS}),
    ChapterStatus.PROVISIONAL_PASS: frozenset(
        {ChapterStatus.MASTERED_M4, ChapterStatus.REMEDIATION}
    ),
    ChapterStatus.PAUSED: frozenset({ChapterStatus.IN_PROGRESS}),
    ChapterStatus.MASTERED_M4: frozenset({ChapterStatus.MASTERED_M5, ChapterStatus.REVIEW_DUE}),
    ChapterStatus.MASTERED_M5: frozenset({ChapterStatus.REVIEW_DUE}),
    ChapterStatus.REVIEW_DUE: frozenset(),
}


def transition_chapter(current: ChapterStatus, target: ChapterStatus) -> ChapterStatus:
    if target not in CHAPTER_TRANSITIONS[current]:
        raise InvalidStateTransition(f"cannot transition chapter from {current} to {target}")
    return target


@dataclass(frozen=True, slots=True)
class Learner:
    learner_id: UUID
    locale: str = "zh-TW"
    timezone: str = "Asia/Taipei"

    def __post_init__(self) -> None:
        EntityId(self.learner_id)


@dataclass(frozen=True, slots=True)
class SessionAttempt:
    session_id: UUID
    learner_id: UUID
    content_version_id: UUID
    status: SessionStatus
    application_version: str
    curriculum_version: str
    chapter_version: str
    item_version: str
    tutor_prompt_version: str
    rubric_version: str
    mastery_policy_version: str
    model_version: str
    provider: str
    temperature: float
    structured_output_schema_version: str
    skill_bundle_hash: str
    started_at: datetime | None = None
    ended_at: datetime | None = None

    @classmethod
    def create(
        cls,
        learner_id: UUID,
        content_version_id: UUID,
        *,
        application_version: str,
        curriculum_version: str,
        chapter_version: str,
        item_version: str,
        tutor_prompt_version: str,
        rubric_version: str,
        mastery_policy_version: str,
        model_version: str,
        provider: str,
        temperature: float,
        structured_output_schema_version: str,
        skill_bundle_hash: str,
    ) -> "SessionAttempt":
        EntityId(learner_id)
        EntityId(content_version_id)
        versions = (
            application_version,
            curriculum_version,
            chapter_version,
            item_version,
            tutor_prompt_version,
            rubric_version,
            mastery_policy_version,
            model_version,
            provider,
            structured_output_schema_version,
            skill_bundle_hash,
        )
        if any(not value.strip() for value in versions):
            raise ValueError("all attempt versions are required")
        if not 0.0 <= temperature <= 2.0:
            raise ValueError("temperature must be between 0.0 and 2.0")
        if len(skill_bundle_hash) != 64 or any(
            character not in "0123456789abcdef" for character in skill_bundle_hash.lower()
        ):
            raise ValueError("skill bundle hash must be a 64-character hexadecimal digest")
        return cls(
            session_id=uuid7(),
            learner_id=learner_id,
            content_version_id=content_version_id,
            status=SessionStatus.SCHEDULED,
            application_version=application_version,
            curriculum_version=curriculum_version,
            chapter_version=chapter_version,
            item_version=item_version,
            tutor_prompt_version=tutor_prompt_version,
            rubric_version=rubric_version,
            mastery_policy_version=mastery_policy_version,
            model_version=model_version,
            provider=provider,
            temperature=temperature,
            structured_output_schema_version=structured_output_schema_version,
            skill_bundle_hash=skill_bundle_hash,
        )

    def transition_to(self, target: SessionStatus, *, now: datetime) -> "SessionAttempt":
        if target not in SESSION_TRANSITIONS[self.status]:
            raise InvalidStateTransition(
                f"cannot transition session from {self.status} to {target}"
            )
        instant = UtcDateTime(now).value
        started_at = instant if target is SessionStatus.STARTED else self.started_at
        ended_at = instant if target in {SessionStatus.COMMITTED, SessionStatus.ABANDONED} else None
        return replace(
            self, status=target, started_at=started_at, ended_at=ended_at or self.ended_at
        )
