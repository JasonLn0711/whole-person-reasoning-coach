from datetime import UTC, datetime

from hypothesis import given
from hypothesis import strategies as st

from reasoning_coach.domain.value_objects import Confidence, Score, UtcDateTime


@given(st.integers(min_value=0, max_value=4))
def test_every_valid_score_round_trips(value: int) -> None:
    assert Score(value).value == value


@given(st.integers(min_value=0, max_value=100))
def test_every_valid_confidence_round_trips(value: int) -> None:
    assert Confidence(value).value == value


@given(st.datetimes(timezones=st.just(UTC)))
def test_every_utc_datetime_round_trips(value: datetime) -> None:
    assert UtcDateTime(value).value == value
