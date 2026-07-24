from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from reasoning_coach.domain.entities import (
    CHAPTER_TRANSITIONS,
    ChapterStatus,
    SessionAttempt,
    SessionStatus,
    transition_chapter,
)
from reasoning_coach.domain.exceptions import InvalidStateTransition
from reasoning_coach.domain.policies.timebox import TimeboxDecision, decide_timebox
from reasoning_coach.domain.value_objects import (
    Confidence,
    EntityId,
    Score,
    UtcDateTime,
    uuid7,
)


def test_session_follows_only_documented_lifecycle_transitions() -> None:
    started = datetime(2026, 1, 1, tzinfo=UTC)
    attempt = SessionAttempt.create(
        learner_id=uuid7(),
        content_version_id=uuid7(),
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
    assert attempt.session_id.version == 7
    assert attempt.status is SessionStatus.SCHEDULED
    attempt = attempt.transition_to(SessionStatus.STARTED, now=started).transition_to(
        SessionStatus.ACTIVE, now=started
    )
    attempt = attempt.transition_to(SessionStatus.PAUSED, now=started).transition_to(
        SessionStatus.ACTIVE, now=started
    )
    assert attempt.status is SessionStatus.ACTIVE

    with pytest.raises(InvalidStateTransition):
        attempt.transition_to(SessionStatus.COMMITTED, now=started)

    with pytest.raises(TypeError):
        attempt.transition_to(SessionStatus.PAUSED)  # type: ignore[call-arg]


def test_chapter_progression_uses_only_documented_transitions() -> None:
    assert set(CHAPTER_TRANSITIONS) == set(ChapterStatus)
    assert (
        transition_chapter(ChapterStatus.LOCKED, ChapterStatus.ELIGIBLE) is ChapterStatus.ELIGIBLE
    )
    assert (
        transition_chapter(ChapterStatus.PROVISIONAL_PASS, ChapterStatus.MASTERED_M4)
        is ChapterStatus.MASTERED_M4
    )
    with pytest.raises(InvalidStateTransition):
        transition_chapter(ChapterStatus.LOCKED, ChapterStatus.MASTERED_M5)


def test_bounded_values_and_utc_time_are_enforced() -> None:
    assert Score(4).value == 4
    assert Confidence(100).value == 100
    with pytest.raises(ValueError):
        Score(5)
    with pytest.raises(ValueError):
        Confidence(-1)
    with pytest.raises(ValueError):
        UtcDateTime(datetime(2026, 1, 1))
    with pytest.raises(ValueError, match="UUIDv7"):
        EntityId.parse(str(uuid4()))


def test_timebox_closes_new_branches_at_twenty_minutes() -> None:
    started = datetime(2026, 1, 1, tzinfo=UTC)
    assert decide_timebox(started, started + timedelta(minutes=17)) is TimeboxDecision.CONTINUE
    assert decide_timebox(started, started + timedelta(minutes=18)) is TimeboxDecision.WRAP_UP
    assert decide_timebox(started, started + timedelta(minutes=20)) is TimeboxDecision.STOP
