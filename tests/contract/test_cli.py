import json
from pathlib import Path

from typer.testing import CliRunner

from reasoning_coach.cli.main import app

runner = CliRunner()


def test_all_content_schemas_require_provenance_and_authoritative_version() -> None:
    for path in Path("content/schemas").glob("*.schema.json"):
        schema = json.loads(path.read_text())
        assert "provenance" in schema["required"]
        assert "provenance" in schema["properties"]
        assert schema["properties"]["schema_version"]["const"] == 1


def test_content_validate_emits_only_machine_result_on_stdout() -> None:
    result = runner.invoke(app, ["content", "validate", "--all", "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert payload["schema_version"] == "1.0"
    assert payload["ok"] is True
    assert payload["data"]["issue_count"] == 0
    assert "INFO" not in result.stdout


def test_content_validate_defaults_to_machine_result_on_stdout() -> None:
    result = runner.invoke(app, ["content", "validate", "--all"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert payload["schema_version"] == "1.0"
    assert payload["ok"] is True


def test_content_validate_rejects_unknown_version(tmp_path: Path) -> None:
    schemas = tmp_path / "schemas"
    schemas.mkdir()
    source = Path("content/schemas")
    for path in source.glob("*.json"):
        (schemas / path.name).write_text(path.read_text())
    (tmp_path / "bad.json").write_text(json.dumps({"kind": "item", "schema_version": "9.0"}))
    result = runner.invoke(
        app,
        ["content", "validate", "--all", "--json", "--root", str(tmp_path)],
    )
    assert result.exit_code == 2
    payload = json.loads(result.stdout)
    assert payload["ok"] is False
    assert payload["error"]["issues"][0]["code"] == "unknown_schema_version"


def test_content_validate_rejects_malformed_document(tmp_path: Path) -> None:
    schemas = tmp_path / "schemas"
    schemas.mkdir()
    for path in Path("content/schemas").glob("*.json"):
        (schemas / path.name).write_text(path.read_text())
    (tmp_path / "broken.yaml").write_text("kind: [unclosed")
    result = runner.invoke(
        app,
        ["content", "validate", "--all", "--json", "--root", str(tmp_path)],
    )
    assert result.exit_code == 2
    payload = json.loads(result.stdout)
    assert payload["error"]["issues"][0]["code"] == "malformed_content"


def test_canonical_assessment_shape_is_accepted_without_enhanced_context(
    tmp_path: Path,
) -> None:
    schemas = tmp_path / "schemas"
    schemas.mkdir()
    for path in Path("content/schemas").glob("*.json"):
        (schemas / path.name).write_text(path.read_text())
    canonical = {
        "kind": "assessment",
        "schema_version": 1,
        "assessment_id": "018f4d7a-1c2b-7abc-8def-0123456789ab",
        "session_id": "018f4d7a-1c2b-7abc-8def-0123456789ac",
        "status": "provisional",
        "scores": {
            "target_execution": 3,
            "mechanism_understanding": 2,
            "counterexample_boundary": 3,
            "transfer": 2,
            "calibration_revision": 3,
        },
        "evidence": [
            {
                "dimension": "mechanism_understanding",
                "answer_span": "使用者原文中的短片段",
                "reason": "此片段呈現了可檢查的機制理解。",
            }
        ],
        "error_codes": ["AS"],
        "confidence_gap": 18,
        "fatal_errors": [],
        "recommended_next_action": "targeted_follow_up",
        "uncertainties": ["未能判斷是否理解邊界條件"],
        "provenance": {"author": "fixture", "created_at": "2026-07-24T00:00:00Z"},
    }
    (tmp_path / "assessment.json").write_text(json.dumps(canonical, ensure_ascii=False))
    result = runner.invoke(
        app,
        ["content", "validate", "--all", "--json", "--root", str(tmp_path)],
    )
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["ok"] is True


def test_content_validate_rejects_unresolvable_assessment_evidence(tmp_path: Path) -> None:
    schemas = tmp_path / "schemas"
    schemas.mkdir()
    for path in Path("content/schemas").glob("*.json"):
        (schemas / path.name).write_text(path.read_text())
    invalid = {
        "kind": "assessment",
        "schema_version": 1,
        "idempotency_key": "assessment-0001",
        "assessment_id": "018f4d7a-1c2b-7abc-8def-0123456789ab",
        "session_id": "018f4d7a-1c2b-7abc-8def-0123456789ac",
        "status": "provisional",
        "answer_text": "abc",
        "scores": {
            "target_execution": 4,
            "mechanism_understanding": 3,
            "counterexample_boundary": 3,
            "transfer": 2,
            "calibration_revision": 3,
        },
        "confidence": 80,
        "evidence": [
            {
                "dimension": "target_execution",
                "answer_span": "xyz",
                "start": 0,
                "end": 3,
                "quote": "xyz",
                "reason": "test mismatch",
            }
        ],
        "error_codes": [],
        "confidence_gap": 10,
        "fatal_errors": [],
        "recommended_next_action": "targeted_follow_up",
        "uncertainties": [],
        "provenance": {"author": "test", "created_at": "2026-07-24T00:00:00Z"},
    }
    (tmp_path / "assessment.json").write_text(json.dumps(invalid))
    result = runner.invoke(
        app,
        ["content", "validate", "--all", "--json", "--root", str(tmp_path)],
    )
    assert result.exit_code == 2
    payload = json.loads(result.stdout)
    assert payload["error"]["issues"][0]["code"] == "assessment_contract"
