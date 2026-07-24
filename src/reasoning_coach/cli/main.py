import json
import logging
from pathlib import Path
from typing import Annotated

import typer

from reasoning_coach.adapters.content.validation import validate_content_tree
from reasoning_coach.adapters.observability.logging import (
    bind_correlation_id,
    configure_logging,
)

app = typer.Typer(no_args_is_help=True, pretty_exceptions_enable=False)
content_app = typer.Typer(no_args_is_help=True)
app.add_typer(content_app, name="content")
logger = logging.getLogger(__name__)


@content_app.command("validate")
def validate_content(
    all_: Annotated[bool, typer.Option("--all", help="Validate schemas and all content.")] = False,
    json_output: Annotated[
        bool, typer.Option("--json", help="Emit the stable JSON result.")
    ] = False,
    root: Annotated[Path, typer.Option("--root", exists=True, file_okay=False)] = Path("content"),
) -> None:
    """Validate versioned content without mutating application state."""
    configure_logging()
    del json_output  # Kept as a compatibility flag; stdout is always versioned JSON.
    request_id = bind_correlation_id()
    if not all_:
        raise typer.BadParameter("--all is required for the Phase 1 validation contract")
    issues = validate_content_tree(root)
    payload = {
        "schema_version": "1.0",
        "ok": not issues,
        "correlation_id": request_id,
        "data": {"validated_root": str(root), "issue_count": len(issues)},
        "error": None
        if not issues
        else {
            "code": "content_validation_failed",
            "issues": [
                {"path": issue.path, "code": issue.code, "message": issue.message}
                for issue in issues
            ],
        },
    }
    output = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    typer.echo(output)
    if issues:
        logger.error("content validation rejected %d issue(s)", len(issues))
        raise typer.Exit(code=2)


if __name__ == "__main__":
    app()
