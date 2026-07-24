from datetime import datetime
from typing import Protocol
from uuid import UUID

from reasoning_coach.domain.entities import Learner, SessionAttempt


class LearnerRepository(Protocol):
    def get(self, learner_id: UUID) -> Learner | None: ...


class SessionRepository(Protocol):
    def add(
        self,
        attempt: SessionAttempt,
        *,
        idempotency_key: str,
        actor: str,
        reason: str,
        occurred_at: datetime,
    ) -> SessionAttempt: ...

    def get(self, session_id: UUID) -> SessionAttempt | None: ...
