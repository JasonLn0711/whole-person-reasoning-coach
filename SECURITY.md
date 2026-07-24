# Security Policy

## Reporting

Report suspected vulnerabilities privately to the repository owner. Include affected version, reproduction steps, impact, and any temporary containment. Do not publish learner data, credentials, prompts containing private answers, or exploit details before remediation is coordinated.

## Supported scope

The current supported target is the unreleased Phase 1 staging baseline. Production operation is not activated.

## Security invariants

- No secrets or private learner answers in Git or logs.
- No direct database access from Hermes skills or cron prompts.
- No unreviewed model output can mutate mastery.
- No automatic dependency, Hermes, migration, cron, or production promotion.
- Dependency and secret scanning findings are release gates, not background warnings.
