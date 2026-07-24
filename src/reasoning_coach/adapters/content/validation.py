import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from pydantic import ValidationError

from reasoning_coach.application.dto import AssessmentCandidateV1

_SCHEMA_BY_KIND = {
    "curriculum": "curriculum.schema.json",
    "chapter": "chapter.schema.json",
    "item": "item.schema.json",
    "assessment": "assessment.schema.json",
    "cron-manifest": "cron-manifest.schema.json",
}


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    path: str
    code: str
    message: str


def _load_document(path: Path) -> Any:
    try:
        text = path.read_text(encoding="utf-8")
        return json.loads(text) if path.suffix == ".json" else yaml.safe_load(text)
    except (OSError, json.JSONDecodeError, yaml.YAMLError) as exc:
        raise ValueError(f"malformed document: {exc}") from exc


def validate_content_tree(root: Path) -> list[ValidationIssue]:
    schema_root = root / "schemas"
    issues: list[ValidationIssue] = []
    schemas: dict[str, dict[str, Any]] = {}
    for kind, filename in _SCHEMA_BY_KIND.items():
        path = schema_root / filename
        try:
            schema = _load_document(path)
            if not isinstance(schema, dict):
                raise ValueError("schema root must be an object")
            Draft202012Validator.check_schema(schema)
            schemas[kind] = schema
        except (ValueError, TypeError) as exc:
            issues.append(ValidationIssue(str(path), "invalid_schema", str(exc)))

    candidates = sorted(
        path
        for path in root.rglob("*")
        if path.is_file()
        and path.suffix in {".json", ".yaml", ".yml"}
        and schema_root not in path.parents
    )
    for path in candidates:
        try:
            document = _load_document(path)
        except ValueError as exc:
            issues.append(ValidationIssue(str(path), "malformed_content", str(exc)))
            continue
        if not isinstance(document, dict):
            issues.append(
                ValidationIssue(str(path), "invalid_root", "document root must be an object")
            )
            continue
        version = document.get("schema_version")
        if version != 1:
            issues.append(
                ValidationIssue(
                    str(path), "unknown_schema_version", f"unsupported version: {version!r}"
                )
            )
            continue
        kind_value = document.get("kind")
        schema = schemas.get(str(kind_value))
        if schema is None:
            issues.append(
                ValidationIssue(str(path), "unknown_kind", f"unsupported kind: {kind_value!r}")
            )
            continue
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        schema_errors = sorted(validator.iter_errors(document), key=lambda item: list(item.path))
        for error in schema_errors:
            location = "/".join(str(part) for part in error.path) or "$"
            issues.append(
                ValidationIssue(str(path), "schema_validation", f"{location}: {error.message}")
            )
        if kind_value == "assessment" and not schema_errors:
            answer_text = document.get("answer_text")
            if isinstance(answer_text, str):
                normalized_answer = " ".join(answer_text.casefold().split())
                for span in document["evidence"]:
                    normalized_span = " ".join(str(span["answer_span"]).casefold().split())
                    if normalized_span not in normalized_answer:
                        issues.append(
                            ValidationIssue(
                                str(path),
                                "assessment_contract",
                                "evidence answer_span must resolve within answer_text",
                            )
                        )
            enhanced_fields = {"idempotency_key", "answer_text", "confidence"}
            has_offsets = all(
                {"start", "end", "quote"} <= set(span) for span in document["evidence"]
            )
            if enhanced_fields <= set(document) and has_offsets:
                try:
                    AssessmentCandidateV1.model_validate(
                        {
                            "schema_version": "1.0",
                            "idempotency_key": document["idempotency_key"],
                            "answer_text": document["answer_text"],
                            "scores": document["scores"],
                            "confidence": document["confidence"],
                            "evidence": [
                                {
                                    "start": span["start"],
                                    "end": span["end"],
                                    "quote": span["quote"],
                                }
                                for span in document["evidence"]
                            ],
                        }
                    )
                except ValidationError as exc:
                    issues.append(
                        ValidationIssue(
                            str(path),
                            "assessment_contract",
                            str(exc.errors(include_url=False)),
                        )
                    )
    return issues
