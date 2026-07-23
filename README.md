# Whole-Person Reasoning Coach

A stability-first, evidence-tracked reasoning curriculum operated through a modular monolith and thin Hermes Agent integration.

## Current state

- Phase: `0 — capability discovery and safety baseline`
- Runtime: staging only; no project cron or gateway enabled
- First implementation target: `A1-S1` vertical slice
- Authoritative goal: [`docs/HERMES_GOAL_PROMPT.md`](docs/HERMES_GOAL_PROMPT.md)
- Execution plan: [`docs/IMPLEMENTATION_PLAN.md`](docs/IMPLEMENTATION_PLAN.md)
- Compatibility evidence: [`docs/compatibility-matrix.md`](docs/compatibility-matrix.md)
- Risk register: [`docs/RISK_REGISTER.md`](docs/RISK_REGISTER.md)

## Safety boundary

The application database will own learning state. Hermes memory and session history are not the learning database. LLM output cannot directly mutate mastery, curriculum approval, cron, migrations, or production configuration.

No production profile, cron job, external delivery, or real learner state exists in this repository at Phase 0.
