from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictDto(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class MutationCommandV1(StrictDto):
    schema_version: Literal["1.0"] = "1.0"
    idempotency_key: str = Field(min_length=8, max_length=200)


class EvidenceSpanV1(StrictDto):
    schema_version: Literal["1.0"] = "1.0"
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    quote: str = Field(min_length=1)


class AssessmentCandidateV1(MutationCommandV1):
    answer_text: str = Field(min_length=1)
    scores: dict[str, int] = Field(min_length=1)
    confidence: int = Field(ge=0, le=100)
    evidence: tuple[EvidenceSpanV1, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_scores_and_evidence(self) -> "AssessmentCandidateV1":
        if any(isinstance(score, bool) or not 0 <= score <= 4 for score in self.scores.values()):
            raise ValueError("all dimension scores must be integers from 0 through 4")
        for span in self.evidence:
            if span.end > len(self.answer_text) or span.start >= span.end:
                raise ValueError("evidence span does not resolve inside answer_text")
            if self.answer_text[span.start : span.end] != span.quote:
                raise ValueError("evidence quote does not exactly match answer_text")
        return self


class ApiResultV1(StrictDto):
    schema_version: Literal["1.0"] = "1.0"
    ok: bool
    correlation_id: str
    data: dict[str, object] = Field(default_factory=dict)
    error: dict[str, object] | None = None
