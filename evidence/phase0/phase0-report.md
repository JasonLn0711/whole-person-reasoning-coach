# Phase 0 Exit Report

**Phase:** Capability Discovery, Safety Baseline and Staging Isolation

**Observed at:** 2026-07-24, Asia/Taipei

**Decision:** Conditional GO to Phase 1 engineering skeleton; NO-GO for project gateway, cron, real learner data or production activation.

## Capability

This phase established a versioned authority surface at
`/home/jnln3799/whole-person-reasoning-coach`, preserved the 3,184-line goal and
783-line implementation plan by SHA-256, mapped Hermes v0.19.0 capabilities,
created a blank staging profile, and exercised its actual Docker terminal
boundary.

## Evidence

### Host and Hermes

- Ubuntu `24.04.4 LTS`, kernel `7.0.0-28-generic`, Asia/Taipei.
- Hermes Agent `0.19.0 (2026.7.20)`, config schema `33`.
- Active operational owner remains `drive-alt-control`.
- Its systemd gateway stayed `active/running`; seven jobs remained active after
  staging creation.
- Hermes update is available (`84` commits at discovery) and was not installed.

### Backup and restore

- Baseline tag: `reasoning-coach-baseline-20260724T002806+0800`.
- Encrypted archive SHA-256:
  `3454d6743ef807243322e44f7b96331126981546a0eae9529e854eb652f8c27a`.
- SQLite online snapshots: 15, all integrity `ok`.
- Encryption/decryption and zstd tests: passed.
- Isolated restore: 4 required surfaces and 15 restored SQLite databases passed.
- Temporary plaintext cleanup: completed.
- Upload: false.
- Archive/key/metadata remain outside Git.

### Staging profile

- Profile: `reasoning-coach-staging`.
- Creation: blank, no bundled skills, no alias clone.
- Profile gateway: stopped.
- Project cron jobs: 0.
- Skills/bundles: 0/0.
- Provider and messaging credential keys: 0.
- Profile/config/env permissions: `0700/0600/0600`.
- Approvals: interactive `manual`; cron `deny`.
- Skill/memory writes: approval required.
- Secret and PII redaction: enabled.

### Docker boundary

Third probe passed after two evidence-producing corrections:

1. `/workspace` as config cwd did not create a host mount; the correct config is
   the host repo path with explicit cwd passthrough, translated by Hermes to
   `/workspace`.
2. `/root/.ssh` returned `PermissionError`; the probe now correctly treats denied
   access as not exposed.

Final observed result:

- cwd `/workspace`; UID/GID `1000/1000`;
- repository, `.git`, `AGENTS.md` and workspace write available;
- host home, root SSH and Docker socket unavailable;
- sensitive environment names present: none;
- terminal network: blocked;
- cross-process persistence: disabled;
- extra volumes/forwarded env: empty.

Residual limitation: the Docker storage driver cannot enforce per-container disk
quota. Host disk monitoring and bounded artifact generation remain activation
gates.

## Compatibility corrections

1. `AGENTS.md` is cwd-only; there is no nested progressive loading.
2. `skills.external_dirs`, `skills.write_approval`, `memory.write_approval` and
   `approvals.cron_mode` are supported by the installed source.
3. Cron model/toolset pinning exists in the runtime/tool contract but not the
   installed create/edit CLI flags.
4. Docker isolates terminal execution, not direct host file tools. Hard agent
   isolation requires minimal `enabled_toolsets` or an independent OS/container
   boundary.
5. Gateway/cron status may report another profile's host-global PID. Profile
   ownership requires metadata, process environment, systemd unit and registry
   path evidence together.

## Exit checklist

- [x] Canonical local Git repository exists on branch `main`.
- [x] Original goal and implementation plan preserved with hashes.
- [x] Capability matrix, risk register, threat model and four ADRs exist.
- [x] Initial backup/restore, DB-integrity and gateway runbooks exist.
- [x] Context behavior verified against installed source and documented.
- [x] Blank staging profile exists without messaging/provider credentials.
- [x] Staging config schema migrated to `33` and hardening values resolved.
- [x] Docker repo-only terminal boundary passed observed execution.
- [x] Baseline encrypted backup and isolated restore passed without production overwrite.
- [x] Production gateway and seven-job scheduler remained active.
- [x] No project gateway, cron job, skill bundle, production profile or real learner state created.
- [x] Repository validation passed on host and staging Docker; this report is included in the initial local Phase 0 commit.

## Residual risks and activation gates

- Key-custody duplicate has filesystem mode `0664`; remediation requires a
  separate explicit change/delete decision.
- Current Drive context found zero copies of the configured backup key; scheduled
  key retrieval needs repair before relying on that path.
- File tools are not bounded by Docker terminal isolation.
- Docker disk quota is unavailable on the current storage driver.
- Staging has no model/provider authentication by design; Phase 1 engineering can
  proceed through the current authorized session, while staging agent acceptance
  remains gated on a separate credential decision.

## Next decision

Proceed to Phase 1 with a Python modular-monolith skeleton, stable CLI, SQLite WAL
schema, deterministic state machine, audit/outbox primitives and architecture
checks. Keep all Hermes cron/gateway, external delivery, model evaluation and
production promotion disabled.
