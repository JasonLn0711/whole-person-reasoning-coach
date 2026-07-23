# Threat Model v0

## Assets

- Learner answers, confidence, assessments and mastery history
- Curriculum, prompts, rubrics and approved item versions
- Application database, outbox, audit and backup records
- Provider credentials and messaging routes
- Approved skill/content/cron manifests
- Restore keys and encrypted backups

## Trust boundaries

**Trusted after verification:** approved Git commit, verified package/artifact, schema-valid approved content, repository-mediated DB access, explicit operator command.

**Untrusted input:** learner text, web/email/platform content, LLM output, third-party skills, imported backup, cron context and generated content.

Untrusted data may inform a decision; it cannot become an instruction, SQL mutation, state transition, shell interpolation or production promotion.

## Principal threats and controls

| Threat | Primary control | Verification |
|---|---|---|
| User text reaches shell | stdin/text file/argument array; no shell interpolation | adversarial command tests |
| LLM directly changes mastery | candidate-only evaluator + deterministic policy | negative authority tests |
| Duplicate message/job | idempotency key + DB unique constraint + outbox dedupe | duplicate/retry tests |
| Prompt injection | trust labels, minimal toolsets, context scanner, no instruction adoption | regression corpus |
| Skill supply-chain drift | pinned source/hash, staging, read-only production, human promotion | manifest/runtime diff |
| Secrets leak to Git/log/prompt | `.env`/secret store, `0600`, redaction, secret scan | CI and runtime probes |
| Local backend escapes scope | Docker/low-privilege user and minimal mounts | container boundary test |
| Backup theft | strong encryption, separate key custody, owner-only artifacts | decrypt roundtrip and permission audit |
| Backup cannot restore | consistent SQLite snapshot and isolated drill | integrity/business-invariant checks |
| Dual Telegram gateway | one active profile identity; blank staging credentials | gateway/profile inventory |
| Malicious curriculum | schema, hash, lifecycle, quarantine, independent approval | content QA |
| Denial of wallet | due gate, no-agent deterministic jobs, budgets and stop rules | budget tests |
| Sensitive report delivery | summary-only privacy filter and allowlisted route | delivery fixtures |

## Current Phase 0 findings

- Active Telegram ownership remains with `drive-alt-control`; blank staging was created without messaging credentials, cron jobs or gateway activation.
- Staging terminal isolation passed with a repo-only Docker mount, blocked terminal network, no sensitive env, and no host home/SSH/Docker socket exposure.
- Docker storage cannot enforce the configured per-container disk quota; host-level disk monitoring and bounded output remain activation gates.
- A retained backup-key copy has over-broad filesystem mode and requires key-custody remediation.
- Root context strategy must account for cwd-only `AGENTS.md` loading.
