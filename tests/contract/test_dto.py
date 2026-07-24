import pytest
from pydantic import ValidationError

from reasoning_coach.application.dto import AssessmentCandidateV1, MutationCommandV1


def test_mutation_requires_nontrivial_idempotency_key() -> None:
    with pytest.raises(ValidationError):
        MutationCommandV1(idempotency_key="short")


def test_assessment_accepts_only_exact_resolvable_evidence() -> None:
    valid = {
        "idempotency_key": "attempt-0001",
        "answer_text": "Evidence matters.",
        "scores": {"target": 4},
        "confidence": 70,
        "evidence": [{"start": 0, "end": 8, "quote": "Evidence"}],
    }
    assert AssessmentCandidateV1.model_validate(valid).scores["target"] == 4
    invalid = {**valid, "evidence": [{"start": 0, "end": 8, "quote": "Wrong"}]}
    with pytest.raises(ValidationError, match="exactly match"):
        AssessmentCandidateV1.model_validate(invalid)


def test_unknown_schema_version_is_rejected() -> None:
    with pytest.raises(ValidationError):
        MutationCommandV1(schema_version="2.0", idempotency_key="attempt-0002")
