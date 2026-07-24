import secrets
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID


def uuid7() -> UUID:
    """Generate an RFC 9562 UUIDv7 with millisecond ordering."""
    unix_ms = (time.time_ns() // 1_000_000) & ((1 << 48) - 1)
    random_a = secrets.randbits(12)
    random_b = secrets.randbits(62)
    value = (unix_ms << 80) | (0x7 << 76) | (random_a << 64) | (0b10 << 62) | random_b
    return UUID(int=value)


@dataclass(frozen=True, slots=True)
class Score:
    value: int

    def __post_init__(self) -> None:
        if isinstance(self.value, bool) or not 0 <= self.value <= 4:
            raise ValueError("score must be an integer from 0 through 4")


@dataclass(frozen=True, slots=True)
class Confidence:
    value: int

    def __post_init__(self) -> None:
        if isinstance(self.value, bool) or not 0 <= self.value <= 100:
            raise ValueError("confidence must be an integer from 0 through 100")


@dataclass(frozen=True, slots=True)
class EntityId:
    value: UUID

    def __post_init__(self) -> None:
        if self.value.version != 7:
            raise ValueError("entity ID must be an RFC 9562 UUIDv7")

    @classmethod
    def parse(cls, raw: str) -> "EntityId":
        return cls(UUID(raw))


@dataclass(frozen=True, slots=True)
class UtcDateTime:
    value: datetime

    def __post_init__(self) -> None:
        if self.value.tzinfo is None or self.value.utcoffset() != UTC.utcoffset(self.value):
            raise ValueError("datetime must be timezone-aware UTC")
