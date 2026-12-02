# Remote AI Hub implementation plan

Status: proposed execution plan. The architecture contract is in remote-ai-hub-architecture.md. The provider execution-mode preflight is in provider-execution-matrix.md. No hub services are implemented by these documents.

The reproducible H0 test protocol and evidence template are in [h0-discovery-runbook.md](h0-discovery-runbook.md). Keep H0 marked open until provider runtime tests, worker isolation tests, and deployment decisions have actual evidence.

## Delivery strategy

Build a thin vertical slice first: one user, one project, one persistent worker, one provider adapter, one bounded task, and one approval-gated branch result. Do not start with a broad dashboard, multi-tenant platform, Kubernetes, or a large agent framework.

## Focused four-module implementation sequence

The coding-agent foundation is decomposed into four independently testable modules. Follow [the six-phase implementation plan](ai-development-orchestrator-plan.md):

1. Workspace Manager — isolated Git worktrees and safe cleanup.
2. Agent Runtime — first Claude Code adapter and structured run results.
3. Agent Router — Opus advisor / Haiku worker routing.
4. DAG Scheduler — dependency-aware bounded parallel dispatch.
5. End-to-end integration — tests, evidence, and reviewable task branches.

This is a decomposition of the existing Hub H2–H4 work, not a second platform roadmap. Keep task status in Engineering OS and run/session data in the Hub.

## H0 — Technical spikes and deployment decisions

Execution protocol: [h0-spike-protocol.md](h0-spike-protocol.md). Infrastructure decision template: [hub-h0-decision-record.md](hub-h0-decision-record.md). Record each provider/version/scenario using `schemas/h0-spike-evidence.schema.json`; CI validates the provider and worker examples through `tests/platform/validate_contracts.py`. H0 remains planned until actual runtime evidence and owner approval exist.

- Use provider-execution-matrix.md as the starting point; verify every claim against exact pinned CLI versions.
- Follow h0-discovery-runbook.md and run one disposable fixture task for each candidate provider: read-only exploration, bounded file edit, denied action, structured output, session resume, cancellation, and credential isolation.
- Validate Docker worker isolation and persistent Git worktree lifecycle using the worker test cases in the runbook.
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

H0 → H1 → H2 → H3 → H4 → H5 → H6.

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
