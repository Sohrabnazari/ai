# Hub control plane (H1)

**Status: built ahead of the H0 gate. Do not deploy.** H1 stays unauthorized in the roadmap until the H0-01 and H0-02 evidence is reviewed and the H0-03 identity and secrets decisions are made. Production start is refused on purpose until an OIDC authenticator exists.

Server runtime for the Remote AI Coding Hub, kept in `hub/` with its own package, CI and versioning. It consumes the kit's contracts and never redefines them.

## Stack

Node 22.12+, strict TypeScript 7, Fastify 5, PostgreSQL 16+ via `pg` (tested on 16 locally; CI runs the server at the runner's client major so backup/restore tools match), Zod 4, Jest 30 with `@swc/jest`, Biome 2, pnpm 10.

## What exists

| Area | Where | Notes |
|---|---|---|
| Task state machine | `src/domain/stateMachine.ts` | Loaded from `registry/task-state-machine.json` (vendored in `src/contracts/`, drift-checked in CI) |
| Schema and migrations | `src/db/migrations.ts`, `src/db/migrate.ts` | Ordered, checksummed, advisory-locked; an edited migration is refused |
| Audit | `audit_events` | Every write is audited in the same transaction; UPDATE, DELETE and TRUNCATE are blocked by triggers |
| Authorization | `src/auth/permissions.ts`, `src/domain/store.ts` | Project role overrides organization role; unknown and invisible projects are both 404. Role-to-permission mapping is proposed, needs sign-off |
| Authentication | `src/auth/authenticator.ts` | Interface plus a dev/test static-token double that refuses production. OIDC waits on the H0-03 IdP choice |
| Idempotency | `idempotent()` in `src/http/util.ts` | `Idempotency-Key` per actor and operation; replay returns the stored response; a reused key with a different body is 422; concurrent retries create one row |
| Concurrency | `applyTransition` | Row lock plus optional `expected_version`; status only changes through state-machine actions |
| Backup and restore | `scripts/backup.sh`, `scripts/restore.sh` | `pg_dump` custom format plus SHA-256; restore verifies the checksum and refuses a non-empty target |
| Approvals | `src/domain/approvals.ts`, `src/domain/transitions.ts` | Entering a state with approval-gated exits opens one pending request per gated action, bound by hash to task id, action, state and version. Only a human with `approval.decide` who is not the requester can decide. Applying needs an approved, unused approval matching the current version; any task change invalidates it. Refusals are audited in their own transaction |
| Workflow runs | `src/domain/runs.ts`, `src/http/runs.ts` | A run instantiates a kit workflow template (vendored, drift-checked) as one execution per step. Roots start `ready`; a step becomes ready when its dependencies succeed. `human_plan` steps wait until the task's plan is approved; `action_bound_human` steps wait for the H4 orchestrator and never auto-run. One running run per task |
| Worker leases | `/api/v1/worker/*` | Service principals claim with `FOR UPDATE SKIP LOCKED`, only from projects where they hold `agent.dispatch`. The lease token is returned once and stored as a SHA-256 hash; heartbeat, events and complete need it. Events are idempotent by sequence. Failures and expired leases retry until `max_attempts`, then fail or time out the run. Cancel stops queued steps at once and flags leased ones, which confirm via complete |
| API | `/api/v1` | 24 of the 44 catalog operations (projects, tasks, plan, approve-plan, dependencies, approvals, workflow runs, execution read/events/logs/cancel, overview, analytics, evidence, reviews); run `node scripts/check-contracts.mjs` |

## Worker runtime (H2)

`src/worker/` is the process that runs on worker hosts. It talks to the Hub only through the worker lease API.

| Part | Where | What it guarantees |
| --- | --- | --- |
| Job envelope | `src/worker/envelope.ts` | The claim carries the execution, repository URL, base ref and execution policy, and no credentials. The worker re-validates every id before it becomes a path, branch or command |
| Workspaces | `src/worker/workspace.ts` | One bare mirror per project (upstream fetched into `refs/remotes/origin/*`, so pruning never touches task branches). One branch per task, `hub/<task>`, so later steps see earlier commits. Writing steps check it out; read-only steps get a detached checkout and any change they make fails the step. The base SHA is recorded before work starts. Git runs on the host with system/global config and hooks off. A `.git` pointer that was replaced or redirected is detected; dirty or tampered worktrees go to `quarantine/` instead of being deleted |
| Command policy | `src/worker/policy.ts` | argv arrays only, never shell strings; bare program names from an allowlist, optionally limited by first argument |
| Sandboxes | `src/worker/sandbox.ts` | `DockerSandbox` applies the H0-02 flags (no network, read-only root, uid 1000, all caps dropped, no-new-privileges, PID/memory/CPU/nofile limits, noexec tmpfs) and needs an image pinned by digest; only the worktree is mounted. `LocalSandbox` is for tests and refuses production. Both scrub the environment, cap output, and kill the process group (or remove the container) on timeout or cancel |
| Worker loop | `src/worker/agent.ts`, `src/worker/main.ts` | Claim, sync, worktree, run, capture (commit, changed files, patch), store artifacts with SHA-256 manifest, complete. Heartbeats extend the lease; a cancel request or a lost lease aborts the running command. The Hub token is read from a file, never from the environment steps could inherit |

The deterministic `CommandStepHandler` maps each step action to a list of commands; the model-driven handler comes with the H3 gateway. Live Docker tests run when `HUB_TEST_DOCKER_IMAGE` is set to a pinned image (CI sets it).

## Model gateway (H3)

Routing happens on the Hub at claim time; execution happens on the worker, through the same sandbox as every other command.

| Part | Where | What it guarantees |
| --- | --- | --- |
| Routing | `src/domain/routing.ts` | Applies `registry/provider-routing.json` (vendored, drift-checked): its hard gates in order, then the default provider first. No ranking signals are invented. Unknown or API billing is refused at the USD 0 ceiling and needs an approval that does not exist yet, so today only Claude Code on its native subscription can be chosen. The step-action to task-class map is a proposal |
| Claims | `claim()` in `src/domain/runs.ts` | A worker that advertises providers only gets steps some provider can route; the decision, every rejected candidate with its gate, and adapter/CLI versions are stored per attempt in `routing_decisions`. A worker that advertises none is command-only |
| Usage | `POST /worker/executions/{id}/usage`, `usage_records` | Append-only (trigger-enforced), per attempt. Provider, model, auth and billing mode come from the routing decision and policy, not the worker. A dollar cost is accepted only for API billing; the subscription's own reported cost is stored separately and never counts as spend. Missing token counts are `unavailable`, not zero |
| Adapter | `src/worker/providers/claudeCode.ts` | Same flags as the H0-01 conformance runner, per mode (read-only tools vs. accept-edits, Bash disallowed in both). Output normalized from the `result` object; unparsed output fails the step |
| Step handler | `src/worker/providers/handler.ts` | Builds the step prompt from the envelope only, with task text quoted as data. Read-only steps run read-only even if the model tries to edit, and any change fails the step (H2 check) |
| Isolation | `DockerSandbox` `network: "provider"` | Provider runs get an operator-supplied egress network and read-only credential mounts outside `/workspace`; plain commands keep `--network none` and never see them. Without a configured network, provider runs are refused. The environment is scrubbed, so `ANTHROPIC_API_KEY` can never switch billing |

Live provider use waits on H0: H0-01 must confirm the Claude Code flags, auth check and whether its config dir can be read-only; H0-03 decides the egress network and the secret store. Until then `authenticated` is an operator assertion in `PROVIDERS_FILE`, and model aliases are configured rather than discovered.

## Orchestration (H4)

| Part | Where | What it guarantees |
| --- | --- | --- |
| Run-driven task states | `src/domain/orchestrator.ts` | Starting a run moves a queued task to `preparing`; successful steps apply `begin_exploration`, `submit_plan`, `submit_for_verification`, `verification_passed`, `review_accepted`, each only if the state machine allows it from the task's current state. Failures leave the task for a human. The step-to-action map is a proposal |
| Plan gate | existing approvals | `submit_plan` opens the plan approval; `implement` stays `awaiting_approval` until a human approves the plan |
| Action-bound publication | `src/domain/approvals.ts`, `releaseActionGate` | `review_accepted` opens the completion approval with an exact effect: repository, `hub/<task>` branch, the head SHA that passed verify and review, and the run. Only after a human approves does the handoff step become ready, and its envelope carries that effect and nothing else. The worker pushes that SHA without force, refuses if the branch moved, and confirms the remote ref. The Hub completes the task with `approve_completion_action` only if what was published equals the approved effect, which consumes the approval |
| Write scopes | `src/domain/scope.ts` | Owner files are exact files, `dir/` or `dir/**`; other wildcards are refused. A run cannot start while another running task in the project has overlapping owner files. A `task_owner_files` step that touches anything outside them fails before commit and its worktree is quarantined |
| Immutable attempts | `execution_attempts` | One row per attempt (worker, provider, model, outcome, outputs), closed exactly once; a trigger refuses later edits |

PR creation, merge and deploy stay disabled: the first release publishes a branch only.

## Operator experience (H5)

- **CLI** (`src/cli/hub.ts`, `bin: hub`): projects, tasks, runs, status, logs, evidence, approvals, approve/reject, approve-plan, cancel and the admin fleet view, all over the HTTP API with the caller's own token (read from `HUB_TOKEN_FILE`).
- **Read models** (`src/http/operator.ts`): `GET /projects/{id}/overview`, `/projects/{id}/analytics` (usage grouped by billing mode, so subscription and API spend are never summed), `/tasks/{id}/evidence` (runs, attempts, routing, usage, approvals, transitions), `/tasks/{id}/reviews`, `/executions/{id}/logs` (plain text from stored events), and `GET /admin/overview` (proposed addition; org admins; only workers that ran the org's work).
- **Runbook and alerts**: [docs/runbook.md](docs/runbook.md).

No web UI yet: the plan says not to build a broad UI before the task and run APIs are stable, and that stability is exactly what H0 review should confirm.

## Hardening (H6)

- [docs/threat-model.md](docs/threat-model.md): assets, trust boundaries, 15 threats each tied to the code and test that mitigates it, and the open risks.
- [docs/support-matrix.md](docs/support-matrix.md): tested versions, supported envelope, recovery matrix, known limitations.
- `test/hardening.test.ts`: cross-organization isolation for people and workers, Hub restart with live leases, duplicate completion, git hooks never running on the host, symlinks to host paths refused before commit, an upgrade rehearsal from the first schema, and a fork bomb stopped by the PID limit (live Docker).

Proposed catalog additions, not in the kit catalog yet:

- `POST /api/v1/tasks/{taskId}/transitions`: the catalog has `/plan` and `/approve-plan` but nothing for the other actions the orchestrator needs.
- `POST /api/v1/worker/claims`, `POST /api/v1/worker/executions/{id}/heartbeat|events|usage|complete` (header `Lease-Token`): the catalog has no worker-facing lease API.

## Run locally

```bash
cd hub
pnpm install
pnpm build
export DATABASE_URL=postgres://postgres@localhost:5432/hub
node dist/db/cli.js migrate
node dist/db/cli.js bootstrap org_demo "Demo" usr_demo
HUB_DEV_TOKENS='{"<24+ char token>":{"id":"usr_demo","type":"user"}}' node dist/server.js
```

## Autonomy policy

A TypeScript port of `tools/platform_policy.py` (milestone U1), checked against the Python engine for the same decisions and snapshot digests (`test/policy.test.ts`).

| Part | Where | What it guarantees |
| --- | --- | --- |
| Policy chain | `src/domain/autonomy.ts`, `autonomy_policies` | organization -> project default profile -> project -> task, least privilege across the chain. Every edit is a new append-only version; organizations get the default `hybrid`/`supervised` policy on bootstrap and on upgrade |
| Profiles | `/execution-profiles`, `execution_profiles` | The built-ins from `registry/execution-profiles.json` (vendored, drift-checked, read-only) plus organization profiles validated against `schemas/execution-profile.schema.json`. A profile's approval fields map to `git.push`, `pull_request.*` and `deployment.*` decisions: a proposed mapping |
| Enforcement | `createRun()`, `claim()` | Starting a run needs `agent.dispatch` not denied (an "approval" decision is satisfied by the human starting it). A worker cannot claim a step whose dispatch, repository write or push is denied; the refusal is stored. Each claimed attempt stores its policy snapshot and keeps it, whatever later edits say |
| Evidence | `/executions/{id}/policy`, `/policy-decisions`, `policy_decisions` | Append-only records of snapshots, resolutions, permission requests and claim refusals, with the snapshot digest and an integrity check |
| Permission requests | `POST /executions/{id}/request-permission` | Judged against the attempt's snapshot: allow is granted, deny is refused and audited, approval opens a normal approval request bound to the execution, attempt and digest |
| Limits | `claim()`, `complete()`, `recordUsage()` | From the effective profile and policy layers: `max_parallel_agents` caps leased steps per project; `timeout_minutes` caps the step timeout sent to the worker; `max_retries` caps attempts below the template's `max_attempts`; API spend past `max_cost` (USD) stops claims for the task and cancels the running attempt. Each attempt stores the settings it ran under |
| Agent selection | `route()` | Applied after the hard gates: `preferred_providers` rank first; `manual` with a list excludes everyone else (`rejected_by: agent_selection`). `round_robin` ranks like `capability_based` until there is shared rotation state |
| Grants | claim envelope `job.policy`, heartbeat, worker `StepCommand.requires` | A command that needs a gated capability runs only if the snapshot allows it or a human granted it. Otherwise the worker requests permission once and fails the attempt with the approval id; after approval, `resume` re-runs it with the grant. Grants are void once the snapshot digest changes |

Policy edits (`PATCH .../execution-config`, profiles) are human-only and need `policy.modify`.

## Integrations (U3, ahead of H0)

| Part | Where | What it guarantees |
| --- | --- | --- |
| Connections | `/integrations/connections`, `integration_connections` | Hold references only: `credential_ref` must be a secret-store URI. Each connection gets an HMAC signing secret, shown once at creation, sealed with `HUB_INTEGRATION_KEY` (AES-256-GCM, bound to the connection id) and never written to the idempotency record. Without the key, integrations are refused (503). Revoking is idempotent and stops ingestion at once |
| Sessions | `POST /integrations/sessions`, `integration_sessions` | External sessions are `observed` or `attached`, namespaced by connection and bound to a task in the connection's project. `managed` is refused: managed work starts as a workflow run. The Hub implements no external control channel yet, so every session reports `controls: []` whatever the adapter claims. Each stores its policy snapshot |
| Events | `POST /integrations/events`, `integration_events` | Authenticated by `x-hub-signature: v1=hmac-sha256(<x-hub-timestamp>.<raw body>)` within 5 minutes, not by bearer token. Deduplicated on (connection, `external_event_id`), append-only, payload redacted and capped at 16 KiB. Terminal session states never move back, and an external event never moves the task |

## Resume and verify

- `POST /executions/{id}/resume` gives a failed, timed-out or cancelled step one more attempt (up to 10) and reopens its run if the run had ended. Steps the run's end cancelled go back to pending. It needs `agent.dispatch` and policy dispatch, and it is refused while the task has another running run.
- `POST /executions/{id}/verify` re-runs the named verify step after a verification that did not pass. Only a succeeded execution with a `head_sha` can be verified, and only when no later writing step changed the branch. The audit record names the execution and SHA.

## Checks

```bash
node scripts/check-contracts.mjs
pnpm lint && pnpm type-check && pnpm exec tsc -p tsconfig.test.json --noEmit
TEST_DATABASE_URL=postgres://postgres@localhost:5432/postgres pnpm test   # creates and drops its own databases
```

## Not done yet

- OIDC (needs the identity provider from H0-03).
- Integrations: no adapter implements attach controls (cancel/resume of external sessions); the signing secret moves to the H0-03 secret store.
- Policy: `max_cost` only sees API spend, which routing still refuses at USD 0, so it cannot trigger until paid providers are allowed. No built-in step handler declares `requires` yet; provider adapters will once H0-01 shows which actions need secrets or network.
- `GET /executions/{id}/events` as `text/event-stream` sends stored events and closes; a held-open live stream needs LISTEN/NOTIFY fan-out (H2).
- Worker: artifacts are stored on the worker's disk; a shared artifact store comes with H5 evidence. Mirror sync is not locked across workers on one host. Push and PR creation are H4 handoff actions.
- Orchestration: checkpointed provider handoff and bounded escalation are not built (they need H0-01 results on session resume). The task branch lives in one worker host's mirror, so publication assumes the persistent workspace volume is shared or the same worker runs the handoff. Push credentials come from `pushConfig` (an H0-03 secret-store decision).
- Gateway: only Claude Code has an adapter; Codex, Gemini, Grok and Cursor stay disabled by policy until H0-01 and a budget exist. No per-task token ceiling yet (the kit has no field for one); attempt and time ceilings apply. Rate limits are left to the provider's own account controls.
- Approval expiry is checked when a decision is made; nothing sweeps expired requests yet.
- Self-approval is refused. A strictly single-user deployment needs an agent to submit plans, or a policy exception.
