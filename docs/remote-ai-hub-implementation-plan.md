# Remote AI Hub implementation plan

Status: proposed execution plan. The architecture contract is in remote-ai-hub-architecture.md. The provider execution-mode preflight is in provider-execution-matrix.md. No hub services are implemented by these documents.

## Delivery strategy

Build a thin vertical slice first: one user, one project, one persistent worker, one provider adapter, one bounded task, and one approval-gated branch result. Do not start with a broad dashboard, multi-tenant platform, Kubernetes, or a large agent framework.

## H0 — Technical spikes and deployment decisions

- Use provider-execution-matrix.md as the starting point; verify every claim against exact pinned CLI versions.
- Run one disposable fixture task for each candidate provider: read-only exploration, bounded file edit, denied action, structured output, session resume, cancellation, and credential isolation.
- Validate Docker worker isolation and persistent Git worktree lifecycle.
- Decide single-user vs multi-user, VPN vs public exposure, OIDC, secret storage, host OS, and concurrency target.
- Benchmark a realistic repository task; record cost, latency, memory, and failure modes.

Exit: evidence-backed decision record, runtime evidence for at least one viable provider, and documented adapter capability gaps.

## H1 — Control-plane foundation

- Decide separate server repository vs isolated service subtree.
- Define versioned OpenAPI contracts for projects, workspaces, tasks, runs, approvals, artifacts, and usage.
- Add OIDC authentication, project-scoped authorization, PostgreSQL migrations, audit events, health/readiness endpoints.
- Implement durable task/run state transitions and idempotency keys.
- Add CLI/API smoke tests and backup/restore automation.

Exit: authenticated project/task CRUD and restart-safe task state.

## H2 — Worker and workspace runtime

- Implement worker manager and pinned worker image.
- Provision persistent per-project checkout volumes.
- Create task-specific branch/worktree with recorded base SHA.
- Enforce non-root execution, resource limits, filesystem boundaries, command policy, network egress, and timeouts.
- Capture logs, exit codes, changed files, patch, and artifacts.
- Support cancellation, heartbeat, lease expiry, cleanup, and crash recovery.

Exit: deterministic worker fixture can clone, run allowlisted commands, return artifacts, and clean up safely.

## H3 — Model gateway and first provider adapter

- Implement internal model gateway interface and server-side credential management.
- Integrate the first provider only after H0 validates its execution mode.
- Add model aliases, provider allowlists, budgets, rate limits, usage attribution, and timeouts.
- Normalize adapter events/errors and persist resolved model/provider versions.
- Add fake-provider contract tests before live credentials.

Exit: task invokes the chosen provider within a hard budget; secrets never enter the project workspace.

## H4 — Orchestration and approvals

- Implement plan approval, scoped implementation, read-only review, verification, and evidence gates.
- Add task dependencies and file ownership conflict checks.
- Make retries create immutable run attempts.
- Bind approvals to exact action payloads.
- Gate branch push and PR creation behind approval; keep merge/deploy disabled in the first release.

Exit: end-to-end task lifecycle with human-approved plan and branch publication.

## H5 — Operator experience

- Add project/workspace/task/run views, streaming status/logs, artifact inspection, usage/budget reporting.
- Add CLI commands for project registration, task submission, status, logs, approvals, and cancellation.
- Add admin views for worker health, queue depth, provider health, and failed runs.
- Add operational runbooks and alerts.

Exit: operator manages tasks without shell access to the control-plane host.

## H6 — Hardening and limited release

- Threat-model control plane, workers, credentials, artifacts, and project isolation.
- Test malicious repository scripts, symlink/path traversal, resource exhaustion, egress restrictions, and cross-project access.
- Test crash/restart, duplicate delivery, stale leases, provider timeouts, budget exhaustion, and rollback.
- Perform backup/restore and upgrade rehearsals.
- Publish a self-hosted release only with explicit threat model and supported operating envelope.

Exit: documented support matrix, recovery procedure, known limitations, and passing regression suite.

## Recommended implementation order

H0 → H1 → H3 → H2 → H4 → H5 → H6. H2 and H3 may proceed in parallel after H1; prioritize the model gateway milestone before moving normal coding execution to remote workers.

Some UI work can run alongside H1/H2, but do not build a broad UI before task/run APIs and the state machine are stable. Do not implement multi-tenant isolation until the requirement is confirmed.

## Repository boundary

Prefer a separate repository for the running hub (for example, ai-hub) and keep this ai repository as the reusable kit. The hub consumes pinned versions of this kit. This avoids coupling server releases, secrets, database migrations, and worker images to template-pack releases.

If a monorepo is preferred, isolate server code under a top-level hub/ with its own package manifest, CI, release version, and deployment lifecycle. Never put server runtime code in core/, providers/, or installable packs/.

## First implementation tickets

1. H0-01: run provider execution-mode fixture against Claude Code, Codex, Cursor, Gemini CLI, and Grok Build; record versions, output contracts, permissions, session resume, cancellation, and auth.
2. H0-02: worker isolation spike with disposable Git fixture and adversarial repository scripts.
3. H0-03: deployment/auth/secret-store decision record.
4. H1-01: OpenAPI contract and domain state machine.
5. H1-02: PostgreSQL schema, migrations, and audit event model.
6. H1-03: OIDC and project-scoped authorization.
7. H2-01: worker image and secure job envelope.
8. H2-02: persistent workspace and Git worktree manager.
9. H2-03: log/artifact capture and worker lease lifecycle.

## Release gates

- No secrets in Git, worker images, task payloads, logs, or project files.
- No project can read another project's workspace or artifacts.
- No worker can access host Docker socket or control-plane database.
- Every external side effect has an approval record and audit event.
- Every run has a budget, timeout, provider/model identity, and immutable artifacts.
- Recovery after worker/API restart is tested.


## Platform alignment and revised execution priority

The platform integration contract is documented in [ai-native-platform-integration.md](ai-native-platform-integration.md). Preserve the existing H0-H6 milestone identifiers; they are runtime milestones inside top-level Phase 7, not new top-level template phases.

The first infrastructure activity is an audit, not deployment.

### H0 — Discovery and technical preflight (no infrastructure changes)

Add these inventory tasks before implementation:

- Inspect the existing server: provider, region, OS, CPU, RAM, disks, storage layout, running services, Docker state, firewall, SSH, public/private networking, DNS, domain, backups, and monitoring.
- Inspect existing Brain, BrainSystem, and Engineering OS capabilities: knowledge retrieval, agent registry, workflow engine, task ledger, session management, MCP, model routing, audit, and project template interfaces.
- Identify what can be reused and what is genuinely missing. Do not create duplicate registries, ledgers, or orchestration services.
- Confirm provider account eligibility, authentication modes, API/CLI licensing constraints, geographic controls, and exact pinned CLI versions.
- Run disposable provider fixtures and worker-isolation tests. Record versions, commands, permission-denial evidence, structured output, cancellation, resume, usage, and credential-isolation results.
- Decide single-user versus multi-user scope, VPN-only versus public exposure, OIDC, secret manager, host OS, retention, concurrency, and resource envelope.
- Produce the topology, data-flow, threat model, service dependency map, resource estimates, decision records, task breakdown, and rollback/approval requirements.

H0 exit criteria: inventory and reuse matrix, evidence-backed provider/worker decisions, explicit unknowns, and approved implementation plan. No services are deployed and no existing server configuration is changed during H0.

### H1 — Secure server and control-plane foundation

Combine the secure server baseline with the control-plane foundation:

- Private administrative access and SSH/firewall hardening without breaking existing access.
- Caddy/TLS only after ingress and identity design is approved.
- Docker/Compose, persistent storage, backup/restore, and health monitoring.
- Versioned API contracts, OIDC/RBAC, PostgreSQL migrations, append-only audit events, idempotent task/run transitions, health/readiness endpoints.
- Keep administrative endpoints private by default.

Exit: authenticated project/task APIs, restart-safe durable state, and verified backup/restore.

### H3 — Model gateway and first provider adapter (priority after H1)

Validate centralized API-backed model access before moving ordinary coding execution to remote workers:

- Implement the internal provider-independent gateway interface.
- Evaluate LiteLLM behind that interface.
- Store provider credentials in a server-side secret manager.
- Add model aliases, allowlists, hard budgets, rate limits, concurrency limits, usage attribution, streaming, timeout, and error normalization.
- Test API-backed model access separately from provider-native CLI OAuth/session execution.
- Verify supported inference geography through provider-side controls; do not infer it from proxy location.
- Use fake-provider contract tests before enabling live credentials.

Exit: one approved provider works within a hard budget, streams correctly, and does not leak credentials into project workspaces or logs.

### H2 — Worker and workspace runtime

Build persistent workspaces after the control-plane contract is stable. H2 and H3 may proceed in parallel after H1, but the first infrastructure user-facing milestone is H3.

- Build pinned, non-root worker images.
- Provision per-project persistent checkouts and task-specific Git worktrees.
- Enforce CPU, memory, disk, process, time, and network-egress limits.
- Keep host Docker socket, control-plane database credentials, and broad host mounts unavailable to workers.
- Capture stdout/stderr, tool events, exit codes, changed files, patches, test reports, and artifacts.
- Implement cancellation, heartbeat, leases, cleanup, checkpoints, and crash recovery.
- Preserve artifacts before deleting failed workers.

Exit: deterministic fixture task can clone, execute allowlisted commands, return verifiable artifacts, and recover/clean up safely.

### H4 — Orchestration and approval integration

- Connect existing Engineering OS task state and Brain context services.
- Add task dependency and non-overlapping file ownership checks.
- Dispatch bounded agent roles using explicit contracts and model policies.
- Use independent read-only reviewer/verifier contexts.
- Make retries immutable run attempts.
- Bind approvals to exact action payloads.
- Gate branch push and PR creation behind approval; keep merge and deployment disabled in the first release.

Exit: one end-to-end bounded task with plan approval, implementation, independent review, verification evidence, and human-approved branch publication.

### H5 — Operator experience

- Provide CLI/API project registration, task submission, status, logs, approvals, cancellation, and artifact inspection.
- Add workspace/task/run views and streaming status.
- Show usage and budgets by user, project, task, provider, and model.
- Add worker health, queue depth, provider health, failure views, alerts, and runbooks.

Exit: an operator can manage tasks without shell access to the control-plane host.

### H6 — Hardening and limited release

- Threat-model control plane, workers, credentials, artifacts, and project isolation.
- Test malicious repository scripts, path traversal, symlinks, resource exhaustion, egress restrictions, and cross-project access.
- Test crash/restart, duplicate delivery, stale leases, provider timeouts, budget exhaustion, and rollback.
- Rehearse backup/restore and upgrades.
- Publish only with a documented support matrix, recovery procedure, known limitations, and passing regression suite.

Exit: evidence-backed limited self-hosted release.

## Milestone mapping

| Earlier infrastructure milestone | Existing hub milestone |
|---|---|
| R0 — Infrastructure/capability audit | H0 |
| R1 — Secure server and control-plane foundation | H1 |
| R2 — Centralized model gateway | H3 |
| R3 — Remote execution and workspaces | H2 |
| R4 — AI Coding Hub orchestration | H4 |
| R5 — Production operations and observability | H5 + H6 |

## Progress and reporting

The top-level reusable kit roadmap contains seven phases. H0-H6 are seven sub-milestones within Phase 7. Report roadmap coverage, branch/PR artifacts, merged/released state, and runtime acceptance separately.

Do not convert the existence of a branch or draft PR into a completion percentage. Runtime completion requires passing CI, pinned-version provider evidence, worker-isolation evidence, approval/audit evidence, and accepted milestone exit criteria.
