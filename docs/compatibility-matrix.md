# Hermes Compatibility Matrix

**Observed runtime:** Hermes Agent `0.19.0`, config schema `33`, Ubuntu `24.04.4`, active profile `drive-alt-control`, checked `2026-07-24 Asia/Taipei`.

## Executive conclusion

Hermes provides the required profiles, cron scheduler, no-agent jobs, workdir binding, bundles, backup/import, checkpoints, gateway and tools. The application must supply deterministic learning state, policy, review scheduling, outbox, content lifecycle, assessment validation and most observability. Host services must supply gateway supervision, encrypted backup, restore drills, disk/integrity checks and incident response.

The largest compatibility correction is context loading: this runtime loads `AGENTS.md` from the exact cwd only. It does not recursively or progressively load nested `AGENTS.md` files. The project will use a concise root `AGENTS.md`, explicit workdirs, focused skills and versioned documentation instead.

## Matrix

| Requirement | Classification | Runtime evidence | Implementation contribution |
|---|---|---|---|
| Dedicated profiles | Supported as-is | `profile list/show/create/export/import` present | Create blank `reasoning-coach-staging`; never clone live messaging credentials |
| Profile isolation | Validated for staging | Blank profile has independent config/env/cron/state, zero skills, stopped profile gateway and no credentials; production gateway and seven jobs remained active | Re-run after any auth/skill/cron addition |
| Skill bundles | Supported as-is | `bundles` CLI present | Add bundles only after thin skills exist |
| External skill dirs | Supported as-is | Runtime source validates `skills.external_dirs` and makes autonomous lifecycle read-only | Use repo-owned external skills during development; install approved copies only at promotion |
| Skill/memory write approvals | Supported as-is | Runtime source and CLI persist both keys; staging resolved values are true | Keep enabled and retain OS read-only/human promotion controls |
| Cron fresh sessions | Supported as-is | Runtime scheduler creates isolated sessions | Prompts remain self-contained |
| Cron no-agent scripts | Supported as-is | CLI/runtime and existing jobs prove behavior | Use for deterministic due/reconcile/health work |
| Cron workdir | Supported as-is | CLI and source prove absolute cwd binding | Point jobs to existing repo root |
| Cron model/toolset pinning | Supported via tool/runtime | API schema supports fields; CLI flags absent | Reconcile through supported tool/API, not internal jobs file |
| Native wakeAgent pre-run gate | Not a native contract | Script stdout injection exists; wakeAgent JSON is project-specific | Application wrapper decides silent/agent path |
| Cron monitors gateway | Not sufficient | Scheduler shares gateway failure domain | External systemd watchdog owns liveness |
| `AGENTS.md` nested loading | Not supported as specified | Runtime source: cwd-only, no recursive walk | Root rules + explicit workdir + focused skills/docs |
| `.hermes.md` parent walk | Supported | Runtime walks toward Git root | Avoid unless Hermes-only inheritance becomes necessary |
| Context scanning/truncation | Supported | Threat scan and dynamic cap in source | Keep root rules concise anyway |
| Full backup/import | Supported | `backup` and `import` CLI | Encrypted host wrapper required for secret-bearing backups |
| Profile export/import | Supported | profile CLI | Use for isolated profile rollback |
| Checkpoints | Supported | checkpoint store CLI | Useful for file writes; not a database backup |
| Docker terminal backend | Validated with residual risk | `/workspace` repo-only mount, host UID/GID, blocked network, no host home/SSH/socket/env leakage passed | Storage driver cannot enforce per-container disk quota; monitor host disk and bound generated artifacts |
| File-tool workspace restriction | Not supported or not found | No workspace-root allowlist was found for direct file/search/patch tools | Use minimal `enabled_toolsets`; for hard isolation run the whole agent under a dedicated OS/container boundary |
| Gateway supervision | Host-supported | systemd unit active, `Restart=always`; watchdog succeeds | Add project-specific health only after app exists |
| Audit/redaction | Supported with plugin/config | audit plugin, encrypted payloads, secret/PII redaction active | Application still needs its own append-only audit |
| Learning DB/state machine | Requires application | No Hermes primitive owns course state | Build modular monolith + SQLite WAL |
| Deterministic mastery | Requires application | LLM/Hermes must not own transition | Pure versioned policy + property tests |
| Transactional outbox | Requires application | Not supplied by Hermes | Same-transaction state/audit/outbox |
| Review scheduler | Requires application | Cron is dispatcher, not education policy | DB review assignments and due calculation |
| Backup/integrity/restore cadence | Requires host service | Existing host automation proves pattern | Add project DB to protected backup after schema exists |

## Version drift

`hermes update --check` reported `84` commits behind `origin/main`. No update was installed because the project requires a staging compatibility suite, pre-update backup and rollback evidence before changing Hermes.

## Status interpretation control

`hermes profile show reasoning-coach-staging` reports the profile gateway as
stopped. `gateway status` and `cron status` may still show the live
`drive-alt-control` PID because their process probe is host-global. Profile
ownership therefore requires profile metadata, systemd unit environment, job
registry path and process environment—not a global PID probe alone.
