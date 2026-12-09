# Hub operator runbook

Status: **draft, built ahead of the H0 gate.** Host, identity provider, secret store, backup target and alert channel are H0-03 decisions; every place that depends on one says so. Nothing here has been exercised on a real Hub host yet.

All commands use the operator CLI (`hub`, `src/cli/hub.ts`) with your own token. It can do nothing the API would not let you do, and it never needs a shell on the control-plane host.

```bash
export HUB_URL=https://<hub-host>          # H0-03
export HUB_TOKEN_FILE=~/.config/hub/token  # file, not an env var, so child processes never inherit it
```

## Daily checks

| Check | Command | Healthy |
| --- | --- | --- |
| Fleet and queue | `hub admin <org_id>` | No `stale` workers; `oldest ready run age` within your SLO; no unexplained failures |
| Approvals | `hub approvals` | Nothing in `approvals expiring in 24h` (from `hub admin`) that someone still needs to decide |
| Readiness | `curl -fsS $HUB_URL/readyz` | `{"status":"ready"}`; `migrations_pending` means a deploy is half done |

## Alerts

Alert routing (pager, chat, email) is an H0-03 decision. Until it exists, poll `GET /api/v1/admin/overview` and `/readyz` from the monitoring system and alert on:

| Alert | Condition | Why it matters | First response |
| --- | --- | --- | --- |
| Hub not ready | `/readyz` non-200 for 2 min | API down, DB unreachable, or migrations pending | [Hub not ready](#hub-not-ready) |
| Worker stale | any worker `stale: true` with `leased > 0` | Its leases will expire and be retried or time out | [Worker lost](#worker-lost) |
| Queue stuck | `queue.ready > 0` and `oldest_ready_run_age_seconds` above SLO | No worker can claim, or no provider can be routed | [Nothing is being claimed](#nothing-is-being-claimed) |
| Failure burst | `failures_24h` grows by more than N in an hour | A bad image, provider outage, or a repo change breaking steps | [Step failures](#step-failures) |
| Approvals expiring | `approvals_expiring_24h > 0` | Expired approvals cannot be used; the task stalls | Decide them, or let them expire and re-open by re-running the step |
| Backup missing | no new backup file for 26 h | Recovery point objective at risk (RPO is an H0-03 decision) | [Backups](#backups) |

## Procedures

### Hub not ready

1. `curl -sS $HUB_URL/readyz`. `database_unavailable`: check PostgreSQL and the connection string. `migrations_pending`: finish the deploy by running `node dist/db/cli.js migrate`; it takes an advisory lock, so a second runner waits rather than racing.
2. A migration that fails with "changed after it was applied" means a shipped migration was edited. Do not edit it back by hand in the database; revert the code change and add a new migration instead.

### Worker lost

Leases are the safety net: an execution whose worker stops heartbeating returns to `ready` once its lease expires (default 120 s), or `timed_out` once `max_attempts` is used up. The reaper runs every 30 s and on every claim.

1. `hub admin <org_id>`: find the worker and its `leased` count.
2. Restart or replace the worker. Its in-flight worktrees stay on disk; a dirty or tampered one is moved to `quarantine/` on release, never deleted.
3. If a step keeps timing out, read `hub logs <execution_id>` before raising `max_attempts`.

### Nothing is being claimed

1. `hub admin <org_id>`: are any workers fresh?
2. If workers are fresh but advertise providers, routing may reject every candidate. `hub evidence <task_id>` shows stored routing decisions only for claimed steps, so check the worker's provider config: `authenticated`, configured models, and whether `claude --version` works inside the worker image.
3. The handoff step never routes to a model; it waits for a human to approve the completion action (`hub approvals`).

### Step failures

1. `hub status <run_id>` then `hub logs <execution_id>`: the termination reason says which command, policy rule, scope check or provider result failed.
2. `changed files outside owner_files` means the step edited files the task does not own: widen the task's owner files deliberately, or fix the step.
3. `read-only step changed files` is a policy violation by the step; treat it as a bug in the step or the model's instructions, not as flakiness.
4. A failed run leaves the task where it was. After fixing the cause, either give the failed step another attempt (`POST /executions/{id}/resume`, which reopens the same run) or start a new run (`hub run <task_id>`). Earlier attempts remain in `hub evidence`.
5. A verification that failed for an infrastructure reason can be re-run against the same implementation output with `POST /executions/{implement_execution_id}/verify` and `{"verification_id": "verify"}`.

### Cancelling work

`hub cancel <execution_id>`. Queued steps cancel at once. A running step is asked to stop on its next heartbeat; the worker kills the command's process group (or removes the container) and reports `cancelled`.

### Backups

Target storage, schedule, encryption and retention are H0-03 decisions. The mechanics exist:

```bash
PG_BIN=/usr/lib/postgresql/16/bin scripts/backup.sh "$DATABASE_URL" /backups/hub-$(date -u +%Y%m%dT%H%M%SZ).dump
# writes the dump and a .sha256 next to it; refuses if pg_dump's major version differs from the server's
```

Restore drill (do this before relying on backups):

```bash
createdb hub_restore_drill
PG_BIN=/usr/lib/postgresql/16/bin scripts/restore.sh /backups/<file>.dump postgres://.../hub_restore_drill
# verifies the checksum, refuses a non-empty target, restores in one transaction
```

Audit, usage and attempt history are append-only in the database. A restore is the only supported way to "undo" them.

### Rotating credentials

- **User and worker tokens**: development uses static tokens; production waits for OIDC (H0-03). Rotation procedure is defined with the identity provider.
- **Provider logins on workers**: re-run the provider's own login on the worker host, then restart the worker so its probe picks it up.
- **Push credentials**: provided through `pushConfig` from the secret store (H0-03).
- **Integration connections**: revoke the connection (`DELETE /integrations/connections/{id}`) and create a new one; the new signing secret is shown once. `HUB_INTEGRATION_KEY` (base64, 32 bytes) seals every signing secret: losing it invalidates all connections, and rotating it means re-creating them until the H0-03 secret store replaces it.

## What operators cannot do (by design)

- Approve their own requests: approvals refuse self-approval.
- Publish anything other than the approved branch and commit: the handoff pushes exactly the approved SHA, without force.
- Edit audit, usage or attempt records: database triggers refuse it.
- Merge or deploy through the Hub: disabled in the first release.
