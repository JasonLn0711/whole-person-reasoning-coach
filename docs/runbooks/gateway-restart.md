# Gateway Restart Runbook v0

The Reasoning Coach has no gateway in Phase 0. `drive-alt-control` remains the
single active Telegram owner; `reasoning-coach-staging` must remain stopped.

## Activation gate

Do not start a project gateway until it has a distinct messaging identity,
allowlisted recipient, backup, rollback, health check, duplicate-polling test and
explicit production confirmation.

## Future restart sequence

1. Confirm the exact profile and systemd unit.
2. Confirm no other gateway owns the same credential.
3. Capture config/profile backup and current cron inventory.
4. Restart only the named unit.
5. Verify systemd active state, Hermes gateway status, one bounded delivery probe
   and unchanged cron inventory.
6. If validation fails, stop the new unit and restore the previous owner.

Never start `reasoning-coach-staging gateway` as a substitute for an application
CLI test.