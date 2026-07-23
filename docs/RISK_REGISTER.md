# Risk Register

| ID | Risk | Likelihood | Impact | Owner | Mitigation / validation gate | State |
|---|---|---:|---:|---|---|---|
| R1 | LLM score is mistaken for an objective measure | Medium | High | Evaluator QA | Evidence spans, anchors, human sample, versioning, dual pass | Open |
| R2 | Gateway/cron failure causes missed reminders | Medium | Medium | Operator | External supervisor, reconciliation, catch-up dedupe | Partially controlled |
| R3 | Hermes update breaks config/skills/cron/context | Medium | High | Operator | Pin current version, staging compatibility suite, backup/rollback | Open; update available |
| R4 | Agent self-modification causes skill/content drift | Medium | High | Human Approver | Staging, approved hashes, production read-only, no self-approval | Open |
| R5 | Large curriculum generation outruns quality | High | High | Education Reviewer | A1-S1 vertical slice, lifecycle, human gate | Controlled by scope |
| R6 | Answers or decisions contain sensitive data | Medium | High | Data Steward | Minimization, encrypted DB/backup, redaction, retention/export/delete | Open |
| R7 | Chat latency breaks 20-minute timebox | High | Medium | Application Owner | Monotonic timestamps, pause/resume, single branch, hard close | Open |
| R8 | Eloquence or confidence inflates evaluator score | High | High | Evaluator QA | Mechanism/evidence/transfer anchors and golden tests | Open |
| R9 | Model changes create score drift | High | High | Evaluator QA | Model pin, registry, regression, linking/discontinuity | Open |
| R10 | DB commit and delivery partially fail | Medium | High | Application Owner | Transactional outbox and idempotency | Open |
| R11 | Native cron cannot monitor its own gateway | High | High | Operator | External systemd unit/watchdog | Existing host control present |
| R12 | Premature services/infrastructure increase fragility | Medium | Medium | Architect | Modular monolith, YAGNI, ADR gate | Controlled by architecture |
| R13 | Excessive notifications cause fatigue | Medium | Medium | Product Owner | One daily nudge, quiet hours, adaptive frequency | Open |
| R14 | Repeated items create test contamination | Medium | High | Education Reviewer | Item separation, retirement history, far transfer | Open |
| R15 | Backup exists but restore fails | Medium | High | Operator | Decrypt roundtrip, isolated restore, monthly drill | Baseline drill passed |
| R16 | Prompt injection crosses web/content boundary | Medium | High | Security Owner | Treat input as data, schema, minimal tools, adversarial tests | Open |
| R17 | Staging duplicates production Telegram polling | Low if gated | Critical | Operator | Blank profile; no copied `.env`/auth; no staging gateway | Controlled by chosen bootstrap |
| R18 | `AGENTS.md` hierarchy assumption is false | Confirmed | Medium | Architect | Cwd-only root rules, explicit workdir, focused skills/docs | Mitigation adopted |
| R19 | Current production-profile terminal backend has broad host access | Confirmed | High | Security Owner | Project staging uses Docker, minimal mount, no home/SSH/Docker socket | Staging controlled; production activation remains gated |
| R20 | Skill/memory autonomous writes bypass review | Medium | High | Operator | Native write approvals enabled in staging plus OS read-only/promotion gates | Controlled in staging |
| R21 | Backup encryption key retained with mode `0664` | Confirmed | High | Key Custodian | Confirm canonical custody, reduce to `0600` or remove duplicate after backup proof | Awaiting separate approval |
| R22 | Backup key lookup in current Drive context returns zero results | Confirmed | Medium | Key Custodian | Keep verified independent key locator; repair Drive account binding before scheduled failure | Open |
| R23 | CLI does not expose cron model/toolset pinning | Confirmed | Medium | Application Owner | Use supported cron tool/API and verify manifest/runtime diff | Open |
| R24 | Existing host health units mix `drive-alt` and `drive-alt-control` ownership | Confirmed | Medium | Operator | Do not reuse blindly; create project-specific units after ownership review | Open |
| R25 | Docker storage driver cannot enforce per-container disk quota | Confirmed | Medium | Security Owner | Host disk alert, bounded artifacts, non-persistent container, no production activation until disk control test | Open |
| R26 | Non-terminal file tools bypass Docker workspace boundary | Confirmed | High | Security Owner | Minimal per-session/job `enabled_toolsets`; dedicated OS/container boundary for hard isolation | Blocks broad-tool production agent |
| R27 | Gateway/cron status can report another profile's global PID | Confirmed | Medium | Operator | Verify profile metadata, unit environment, registry path and process owner together | Documented control |

## Risk acceptance rule

P1/P2 data-integrity, privacy, credential, backup/restore, gateway duplication and deterministic-state risks block promotion. P3/P4 issues may enter a dated backlog only with owner, bounded impact and validation date.
