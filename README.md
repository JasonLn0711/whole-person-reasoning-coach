# Whole-Person Reasoning Coach

A stability-first, evidence-tracked reasoning curriculum built as a Python modular monolith with thin Hermes Agent integration.

## Current capability

Phase 1 establishes the engineering contract: pure domain state machines, versioned DTO/content schemas, SQLite WAL persistence, Alembic migrations, a stable JSON CLI, structured logging, and CI quality gates. Runtime remains staging-only; no project cron, production profile, gateway, delivery, or real learner state is enabled.

## Architecture

Dependencies point inward:

```text
CLI / Hermes / persistence adapters → application → domain
                              ports ↗
```

The application database owns learning state. LLM output is untrusted candidate material and cannot directly mutate mastery. See [architecture](docs/architecture.md), [data governance](docs/data-governance.md), and the accepted [ADRs](docs/adr/).

## Development

Python 3.11+ and `uv` are required.

```bash
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest tests/unit tests/property tests/contract -q
uv run pytest tests/integration -q
uv run alembic upgrade head
uv run reasoning-coach content validate --all --json
uv run pip-audit
```

The default Alembic URL is `sqlite:///var/reasoning_coach.db`. Override it for isolated staging or tests; production never auto-migrates at application startup.

## CLI contract

`reasoning-coach content validate --all --json` emits one versioned JSON document on stdout. Logs go to stderr. Exit codes:

- `0`: validated successfully
- `2`: invalid arguments, malformed content, unknown version/kind, or schema rejection
- `1`: unexpected execution failure

Every future mutation command must accept an `--idempotency-key`. Destructive commands additionally require a human-issued confirmation token and remain outside Phase 1.

## Authoritative references

- [Goal prompt](docs/HERMES_GOAL_PROMPT.md)
- [Implementation plan](docs/IMPLEMENTATION_PLAN.md)
- [Compatibility evidence](docs/compatibility-matrix.md)
- [Risk register](docs/RISK_REGISTER.md)
- [Phase 0 evidence](evidence/phase0/phase0-report.md)
