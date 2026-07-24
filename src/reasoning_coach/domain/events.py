from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, slots=True)
class DomainEvent:
    event_id: UUID
    event_type: str
    occurred_at: datetime
    aggregate_id: UUID
    payload: Mapping[str, object]
