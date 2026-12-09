# Support matrix and known limitations (draft)

Status: **not released.** This is the operating envelope the code was built and tested for. A release needs the H0 gate closed and the items marked H0 confirmed on the real Hub host.

## Tested envelope

| Component | Version tested | Notes |
| --- | --- | --- |
| Node.js | 22.23.5 | `engines: >=22.12`; CI pins 22.23.5 (22.12 ships corepack with expired npm keys) |
| PostgreSQL | 16 (local), runner's client major in CI | `pg_dump`/`pg_restore` must match the server major; the scripts refuse otherwise |
| Docker Engine | 29.9.3 (local), GitHub-hosted runner | Isolation flags from the H0-02 suite; image pinned by digest |
| Git | 2.43 | Worktrees, `--porcelain -z` |
| OS | Linux x86_64 | Not tested on macOS or Windows hosts |
| Provider | Claude Code via a fake CLI only | **No live provider has run.** Flags mirror the H0-01 runner |

## Supported features

- One Hub, one PostgreSQL, one or more worker hosts sharing the workspace volume (or one worker host).
- Workflow `feature-delivery@1.0.0` only.
- Providers: Claude Code on native subscription; every other provider disabled by policy.
- Publication: push of the task branch at the approved commit. No PR creation, merge or deploy.

## Recovery

| Failure | Recovery | Tested |
| --- | --- | --- |
| Worker crash | Lease expires; step retried until `max_attempts`, then `timed_out` | `runs.test.ts` |
| Hub restart | Leases and state are in PostgreSQL; workers continue with their lease tokens | `hardening.test.ts` |
| Duplicate completion | Applied once; repeats get `lease_lost` | `hardening.test.ts` |
| Database loss | `scripts/restore.sh` from a checksummed `pg_dump -Fc` backup | `backup.test.ts` |
| Upgrade | Ordered, checksummed migrations under an advisory lock; data from older schemas survives | `hardening.test.ts` |
| Edited shipped migration | Startup refuses: "changed after it was applied" | `api.test.ts` |
| Failed run | Task stays put; start a new run; prior attempts kept as evidence | `orchestration.test.ts` |

Procedures: [runbook.md](runbook.md). Threats: [threat-model.md](threat-model.md).

## Known limitations

- Production start is refused until OIDC exists (H0-03).
- Provider auth is an operator assertion; models are configured aliases, not discovered (H0-01).
- Task branches live in a worker host's mirror; multi-host fleets need the shared persistent volume.
- No checkpointed cross-provider handoff or escalation.
- Logs over the API come from stored events; full stdout/stderr stay on the worker.
- No API rate limiting; no web UI.
- Step-to-task-class and step-to-task-action mappings are proposals the kit does not define yet.
