#!/usr/bin/env python3
"""Deterministic Phase 0 repository validation."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "README.md",
    "AGENTS.md",
    ".gitignore",
    "docs/HERMES_GOAL_PROMPT.md",
    "docs/IMPLEMENTATION_PLAN.md",
    "docs/compatibility-matrix.md",
    "docs/RISK_REGISTER.md",
    "docs/threat-model.md",
    "docs/adr/ADR-0001-modular-monolith.md",
    "docs/adr/ADR-0002-application-owned-state.md",
    "docs/adr/ADR-0003-three-scheduler-boundaries.md",
    "docs/adr/ADR-0004-context-and-skill-layout.md",
    "docs/runbooks/backup-restore.md",
    "docs/runbooks/db-integrity.md",
    "docs/runbooks/gateway-restart.md",
    "ops/hermes-capabilities.json",
    "evidence/phase0/docker-write-probe.txt",
    "evidence/phase0/phase0-report.md",
)
EXPECTED_HASHES = {
    "docs/HERMES_GOAL_PROMPT.md": "46ab4cdb947c5fbaacde57e4d0efad6277ff5dd3c237aa8d7cb72b3e2a0ce356",
    "docs/IMPLEMENTATION_PLAN.md": "3a0c900fe4db44ba4eaaa6d8c84f851291a6520ced8e5c0fec46287e901bc337",
}
SECRET_PATTERNS = {
    "aws_access_key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "github_pat": re.compile(r"ghp_[A-Za-z0-9]{36}"),
    "openai_style_key": re.compile(r"sk-[A-Za-z0-9_-]{24,}"),
    "telegram_bot_token": re.compile(r"\b\d{8,12}:[A-Za-z0-9_-]{30,}\b"),
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
}
ARCHIVE_SUFFIXES = (".key", ".pem", ".enc", ".zip", ".tar.gz", ".tar.zst")
LINK_RE = re.compile(r"!?(?:\[[^\]]*\])\(([^)]+)\)")
EXCLUDED_LINK_SOURCES = {"docs/HERMES_GOAL_PROMPT.md", "docs/IMPLEMENTATION_PLAN.md"}
EXCLUDED_TREES = {".git", ".venv", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".hypothesis"}


def is_repository_source(path: Path) -> bool:
    return not (set(path.relative_to(ROOT).parts) & EXCLUDED_TREES)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def main() -> int:
    for relative in REQUIRED:
        if not (ROOT / relative).is_file():
            fail(f"required file missing: {relative}")

    for relative, expected in EXPECTED_HASHES.items():
        observed = digest(ROOT / relative)
        if observed != expected:
            fail(f"source hash mismatch: {relative}: {observed}")

    capability = json.loads((ROOT / "ops/hermes-capabilities.json").read_text())
    if capability.get("schema_version") != 1:
        fail("unexpected capability schema version")
    if capability.get("backup_baseline", {}).get("isolated_restore") != "passed":
        fail("isolated restore evidence is not passed")
    if capability.get("staging_validation", {}).get("terminal_network") != "blocked":
        fail("staging terminal network boundary is not passed")

    text_files = [p for p in ROOT.rglob("*") if p.is_file() and is_repository_source(p)]
    forbidden_archives = [
        str(p.relative_to(ROOT)) for p in text_files if p.name.endswith(ARCHIVE_SUFFIXES)
    ]
    if forbidden_archives:
        fail(f"secret/archive material present in repo: {forbidden_archives}")

    secret_hits: list[str] = []
    for path in text_files:
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for name, pattern in SECRET_PATTERNS.items():
            if pattern.search(content):
                secret_hits.append(f"{path.relative_to(ROOT)}:{name}")
    if secret_hits:
        fail(f"high-confidence secret patterns found: {secret_hits}")

    broken_links: list[str] = []
    for source in ROOT.rglob("*.md"):
        if not is_repository_source(source):
            continue
        relative_source = str(source.relative_to(ROOT))
        if relative_source in EXCLUDED_LINK_SOURCES:
            continue
        content = source.read_text(encoding="utf-8")
        for raw in LINK_RE.findall(content):
            target = raw.strip().split()[0].strip("<>")
            if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            local = unquote(target.split("#", 1)[0])
            if local and not (source.parent / local).resolve().exists():
                broken_links.append(f"{relative_source} -> {target}")
    if broken_links:
        fail(f"broken local Markdown links: {broken_links}")

    print(
        json.dumps(
            {
                "status": "ok",
                "required_files": len(REQUIRED),
                "source_hashes": len(EXPECTED_HASHES),
                "files_scanned_for_secrets": len(text_files),
                "broken_links": 0,
                "forbidden_archives": 0,
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
