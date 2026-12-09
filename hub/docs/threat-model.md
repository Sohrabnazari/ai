# Hub threat model (draft)

Status: **draft, built ahead of the H0 gate.** It describes the code in `hub/` as of the H6 PR. Deployment-specific controls (host, network, identity provider, secret store) are H0-03 decisions and are marked as such. Each mitigation names the code or test that implements it; anything without one is listed under open risks.

## Assets

| Asset | Where it lives | Why it matters |
| --- | --- | --- |
| Project source and task branches | Worker mirrors and worktrees; project remotes | Confidentiality across projects; integrity of what gets published |
| Provider subscriptions and credentials | Worker hosts (provider login), mounted read-only for provider runs | Quota, billing, account standing |
| Push credentials | Secret store via `pushConfig` (H0-03) | Write access to customer repositories |
| Control-plane database | PostgreSQL | Tasks, approvals, audit, usage, attempts |
| Human approvals | `approval_requests` | The only authority for plan execution and publication |
| Audit, usage and attempt history | Append-only tables | Accountability and cost attribution |

## Trust boundaries

1. **Person ↔ Hub API**: bearer credentials; OIDC in production (H0-03). Static tokens are refused when `NODE_ENV=production`.
2. **Worker service ↔ Hub API**: service principal per worker fleet, scoped by organization membership; per-execution lease tokens.
3. **Worker process ↔ step sandbox**: the step (repository scripts, model CLI) is untrusted.
4. **Hub ↔ project remotes**: fetch over https; push only for an approved effect.
5. **Model output ↔ everything else**: model text is untrusted data.

## Threats and mitigations

| # | Threat | Mitigation | Evidence |
| --- | --- | --- | --- |
| T1 | A person reads or changes another project's data | Project-scoped roles; unknown and unauthorized resources both return 404 | `api.test.ts`, `hardening.test.ts` (cross-organization) |
| T2 | A worker claims another organization's work | Claims filter by the service principal's `agent.dispatch` membership | `hardening.test.ts` |
| T3 | A stolen or stale lease drives an execution | Lease tokens are random, stored only as SHA-256, checked on every call, and expire; completion is single-use | `runs.test.ts`, `hardening.test.ts` (restart, duplicate completion) |
| T4 | A repository script escapes the workspace | Docker: no network, read-only root, uid 1000, cap-drop ALL, no-new-privileges, PID/memory/CPU/nofile limits; only the worktree is mounted | H0-02 suite; `worker.test.ts` and `hardening.test.ts` (live Docker) |
| T5 | Host-side git executes repository-controlled code | Git on the host runs with hooks disabled, system/global config ignored, and symlink checkout off | `hardening.test.ts` (hook does not run) |
| T6 | A step tampers with git metadata to redirect host git | `.git` must be a regular file pointing at this execution's worktree metadata; otherwise quarantine | `worker.test.ts` |
| T7 | A step plants a symlink to a host path for a later reader | Changed symlinks resolving outside the worktree fail the step before commit | `hardening.test.ts` |
| T8 | A step writes outside its scope | Read-only steps fail on any change; writing steps fail on files outside `owner_files`, before commit; overlapping owner files block parallel runs | `worker.test.ts`, `orchestration.test.ts` |
| T9 | Secrets leak into steps | Steps get a scrubbed environment (no worker token, no `ANTHROPIC_API_KEY`); tokens are read from files; provider credential mounts are read-only and only for provider runs | `worker.test.ts`, `gateway.test.ts` |
| T10 | Silent paid usage | Routing refuses unknown/API billing at the USD 0 ceiling and without approval; a dollar cost is refused for subscription usage | `gateway.test.ts` |
| T11 | Publishing something other than what a human approved | Completion approval binds repository, branch, head SHA and run; the worker pushes that SHA without force and refuses a moved branch; the Hub completes only if the published effect matches | `orchestration.test.ts` |
| T12 | Self-approval or approval replay | Approver ≠ requester (DB check); approvals are hash-bound to task version and single-use; any task change invalidates them | `approvals.test.ts` |
| T13 | History rewriting | Audit, usage and closed attempts are append-only by trigger | `api.test.ts`, `gateway.test.ts`, `orchestration.test.ts` |
| T14 | Prompt injection through task text or repository content | Task text is quoted as data in the prompt; tool allowlists per mode (Bash disallowed); the sandbox and scope checks hold regardless of what the model is persuaded to do | Design; no model-behavior test (needs a live provider) |
| T15 | Resource exhaustion of the Hub | Body limit 256 KiB; paged reads; event batches ≤ 500 | Code review only |
| T16 | Forged, replayed or oversized integration events | Per-connection HMAC over timestamp and raw body, 5-minute window, constant-time compare; dedup on (connection, event id); revoked connections rejected; payloads redacted and capped at 16 KiB; an external event never moves the task or a terminal session | `integrations.test.ts` |
| T17 | Integration secrets at rest | `credential_ref` accepts only secret-store URIs; signing secrets are sealed with `HUB_INTEGRATION_KEY` (AES-256-GCM bound to the connection id) and never written to idempotency records | `integrations.test.ts` |
| T18 | An agent widens its own autonomy | Policy edits are human-only; `policy.modify` and `budget.increase` are never self-authorized; each attempt keeps the snapshot it was claimed under; permission requests are judged against that snapshot | `policy.test.ts`, `policy-routes.test.ts` |

## Open risks (not mitigated yet)

- **Identity**: no OIDC yet; production start is refused until it exists (H0-03).
- **Egress for provider runs**: requires an operator network limited to provider endpoints; the Hub does not create or verify it (H0-03).
- **Writable provider config**: whether Claude Code needs a writable config dir is unverified (H0-01). If it does, the credential mount design changes.
- **Worker host compromise**: a compromised worker host holds provider logins and its mirrors. Isolation is per step, not per host.
- **Shared mirrors**: one host's mirrors serve every project on it; cross-project isolation on a host relies on the worker process, not the OS.
- **No rate limiting** on the API.
- **Artifacts** live on worker disks without integrity protection beyond the SHA-256 manifest the Hub stores.
- **Model behavior** is not evaluated; review and verification steps are only as good as their commands or the model.
