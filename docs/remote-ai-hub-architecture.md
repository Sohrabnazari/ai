# Remote AI Server and Coding Hub

Status: architecture specification only. This document does not claim that a server or worker runtime has been implemented.

## Goals

Provide one self-hosted control plane for AI-assisted software engineering across multiple repositories and providers. It must keep project workspaces persistent across workstation sessions, centralize model/provider routing and usage policy, orchestrate bounded tasks across specialized agents, reuse this repository's generic contracts and capability packs, and pause for human approval at consequential boundaries.

## Non-goals for the first release

- Fully autonomous engineering organization.
- Replacing provider-native IDEs or CLIs.
- Running untrusted repository code on the control-plane host.
- Kubernetes as a prerequisite.
- A universal proxy for every provider's interactive OAuth/session protocol.

## System architecture

| Component | Responsibility |
|---|---|
| Web/API control plane | Users, projects, tasks, approvals, session lifecycle, audit views |
| Orchestrator | Durable task state machine, dependencies, retries, policy checks |
| Model gateway | Provider routing, model aliases, credentials, budgets, rate limits, usage |
| Provider adapters | Translate normalized jobs into provider API or CLI execution |
| Worker manager | Provision, resume, stop, and destroy isolated workspaces |
| Worker runtime | Run coding agents and project commands inside a sandbox |
| Workspace storage | Persistent project checkout, task worktrees, bounded caches |
| PostgreSQL | Durable users, projects, tasks, runs, approvals, policies, audit metadata |
| Queue/cache | Dispatch, leases, heartbeats, transient coordination |
| Artifact storage | Logs, patches, test reports, evidence bundles |

The control plane and worker plane are separate trust boundaries. Workers must not receive database credentials, host Docker access, or unrestricted provider secrets.

## Deployment topology

Start with a self-hosted Docker Compose deployment of separately restartable services. Keep service boundaries so workers can later move to multiple hosts.

Developer/browser/CLI connects over HTTPS and OIDC to the API. The API persists state in PostgreSQL and dispatches work through a queue to the orchestrator. The orchestrator requests model calls through a gateway and asks the worker manager to provision an isolated worker. The worker uses a persistent project checkout plus a task-specific Git worktree, runs one provider adapter, and returns logs, patches, test results, and evidence to artifact storage.

Do not run agent processes inside the API container. Workers are disposable compute instances with persistent workspace volumes, not privileged long-lived pets.

## Four-module AI-assisted development core

The first coding workflow is intentionally implemented as four small modules rather than a general-purpose agent framework:

| Module | Responsibility | Existing owner boundary |
|---|---|---|
| Agent Router | Resolve advisor/worker roles to provider and model | Model/provider policy |
| DAG Scheduler | Validate dependencies and dispatch ready tasks within concurrency limits | Orchestration |
| Agent Runtime | Launch the provider CLI/SDK and normalize events/results | Provider adapter execution |
| Workspace Manager | Create, inspect, and clean task-specific Git worktrees | Worker/workspace lifecycle |

The initial Claude profile uses Opus for the primary advisor and Haiku for every delegated task worker. Start with three concurrent workers and one Git worktree per implementation task. Reuse the Engineering OS task/evidence contracts; do not create a second task state machine.

Detailed module contracts and the six-phase delivery plan are in [ai-development-orchestrator.md](ai-development-orchestrator.md) and [ai-development-orchestrator-plan.md](ai-development-orchestrator-plan.md). This repository stores the reusable contracts; runtime implementation remains in the separate Hub repository.

## Domain model

- User: authenticated principal and roles.
- Project: repository URL, default branch, policy profile, allowed providers, workspace template.
- Workspace: isolated checkout and persistent volume for one project.
- Task: requested outcome, acceptance criteria, priority, dependencies, allowed paths, autonomy policy.
- Run: one attempt bound to provider, model, worker, budget, and immutable config snapshot.
- Agent role: capability such as Explorer, Planner, Implementer, Reviewer, Verifier, or Release Manager; never a model name.
- Approval: human decision attached to the exact pending action payload.
- Artifact: patch, log, test report, or evidence bundle.
- Usage event: provider/model/token/cost/latency attribution.
- Audit event: append-only record of state transitions, approvals, policy decisions, and side effects.

Task and project data belongs in the hub database and/or target project checkout, never in this template repository.

## Task lifecycle

queued → preparing → exploring → awaiting_plan_approval → implementing → verifying → awaiting_review → awaiting_action_approval → completed.

Any active state may become blocked, failed, or cancelled.

1. Every task declares project, base revision, acceptance criteria, write scope, and budget.
2. Planner-proposed subtasks are validated for dependencies and file ownership before dispatch.
3. Parallel tasks must have non-overlapping write scopes unless a merge coordinator serializes them.
4. Implementers use task-specific branches/worktrees.
5. Reviewers and verifiers use separate read-only contexts by default.
6. Evidence comes from tool results and exit codes, not agent assertions.
7. Completion is blocked until required checks and evidence exist.
8. Retries create new immutable run attempts; prior logs and decisions remain available.

## Semi-autonomous approval policy

The default mode is semi-autonomous. The hub may explore, plan, edit within an approved scope, run allowlisted checks, and prepare a branch/PR. It must pause before:

- Expanding write scope or changing protected paths.
- Installing dependencies or running commands outside the project's allowlist.
- Accessing secrets or external systems not explicitly granted to the task.
- Pushing branches, opening/updating PRs, merging, releasing, or deploying.
- Database migrations, destructive operations, production access, or infrastructure changes.
- Increasing a task budget or switching to a provider with materially different cost/data handling.

Approval is bound to the exact action payload and expires if that payload changes.

## Model gateway and provider access

The gateway is the central policy/accounting point, not a claim that every coding agent can use one identical API.

- Expose an OpenAI-compatible endpoint for supported API-backed model calls where feasible.
- Maintain provider adapters for provider-specific APIs and model capabilities.
- Use policy-defined aliases such as fast, balanced, and reasoning; persist the resolved provider/model on every run.
- Enforce per-user, per-project, and per-task budgets, concurrency, rate limits, and provider allowlists.
- Normalize usage, latency, errors, and request IDs.
- Keep provider keys in a server-side secret store; never commit keys or copy them into project repositories.
- Treat interactive CLI authentication separately. If a CLI requires user OAuth/session state, use a documented credential broker or explicit worker-local login. Do not imply an API proxy transparently supports it.
- Do not log prompts or source contents by default; content logging requires explicit policy and retention controls.

A routing layer such as LiteLLM may sit behind a narrow internal gateway interface. Keep orchestration independent of that vendor.

## Provider adapter contract

Each adapter declares provider/version, execution modes (API, headless CLI, interactive CLI), capabilities, credential mode/scopes, input contract, output contract, cancellation/timeout/heartbeat/resume behavior, and whether it supports read-only mode, tool restrictions, and structured output.

Inputs include task, role, instructions, repository/worktree, allowed tools, budget, and timeout. Outputs include structured status, patch/artifact references, tool events, usage, and exit reason. An adapter must never silently weaken policy when a provider lacks a control; unsupported controls are explicit capability gaps.

## Worker isolation

Each job runs as a non-root identity with a task-scoped checkout/worktree, CPU/memory/disk/process/time limits, controlled network egress, and captured stdout/stderr, exit codes, changed files, patch, and test artifacts. Workers receive no host Docker socket, host home directory, or control-plane secrets. Shared templates are read-only; only the task workspace and bounded caches are writable.

Persistent workspaces retain checkouts and caches. Task worktrees and run containers are separately disposable. Preserve artifacts before deleting a failed worker.

## Security baseline

- OIDC authentication and project-scoped authorization.
- TLS at external boundaries; encrypted database, volume, and backup storage.
- Secret manager integration and short-lived scoped credentials.
- Signed job claims and expiring worker leases.
- Container isolation initially; evaluate gVisor/Firecracker before untrusted multi-tenant execution.
- Egress controls, command allowlists, resource quotas, pinned images.
- Append-only audit trail for approvals and side effects.
- Dependency/image scanning and tested backup/restore.
- Explicit retention/deletion policy for code, logs, prompts, and artifacts.

This is not a security certification. Public multi-tenant hosting requires a separate threat model and penetration testing.

## Initial technology defaults

| Concern | Initial choice |
|---|---|
| API/control plane | TypeScript service, Fastify or NestJS |
| Web UI | Next.js; optional after API/CLI |
| Database | PostgreSQL |
| Queue | Redis + BullMQ; database remains source of truth |
| Model routing | LiteLLM behind an internal gateway interface |
| Worker runtime | Docker/Compose initially |
| Workspace | Git worktrees on persistent per-project volumes |
| Artifacts | S3-compatible object storage or filesystem adapter |
| Auth | OIDC identity provider |
| Observability | OpenTelemetry, Prometheus/Grafana, structured logs |

These are defaults, not irreversible contracts. Validate provider CLI licensing, headless support, authentication, and resource use before finalizing adapters.

## Integration with this repository

This repository remains the generic source of templates and contracts. The hub pins a kit version/commit per project, installs selected packs into the target checkout, and snapshots instruction versions, pack versions, provider adapter versions, and project policy for each run. Runtime tickets, tasks, workspaces, and artifacts remain in the target repository or hub data store. The Phase 8 production-engineering pack provides reusable project-local team roles, workflows, policies, and templates. It is a client-side capability pack, not the hub server implementation; the hub may consume a pinned version.

## First usable release acceptance criteria

1. Authenticated user can register a Git repository and create a project.
2. Hub provisions a persistent isolated workspace and clones the repository.
3. User submits a bounded task with acceptance criteria and budget.
4. Orchestrator dispatches one supported provider adapter to a worker.
5. Worker runs a coding agent in a task worktree and returns patch plus logs.
6. Hub runs independent read-only review and an allowlisted verification command.
7. User inspects progress, logs, artifacts, and usage.
8. Hub pauses before push, PR, merge, deploy, or any policy-gated action.
9. Worker/API restart does not lose task state; run is recovered or explicitly failed.
10. Clean deployment can be installed, backed up, restored, and upgraded.

## Decisions requiring a technical spike

- First provider execution mode (API vs headless CLI) and licensing constraints.
- Single-user vs multi-user deployment; authorization design depends on this.
- Host OS, worker capacity, GPU needs, and concurrency target.
- VPN-only vs public internet exposure.
- OIDC provider and secret manager.
- Retention for source snapshots, prompts, logs, and artifacts.


## Optional Dify workflow integration

Dify can be used as an external workflow runtime for selected AI application flows. The Hub invokes Dify through an authenticated API or explicitly granted MCP tool and records workflow version, provider/model, usage, latency, and terminal status against its own run record.

Dify is not a substitute for the Hub orchestrator or model gateway:
- Hub task/run/approval state remains authoritative.
- Dify workflow routing applies only to model calls inside that workflow; it does not transparently reroute native Claude Code, Codex, Cursor, or OpenCode sessions.
- Use the Hub gateway (LiteLLM is a candidate implementation) when API-backed model calls need centralized policy and usage accounting.
- Keep provider-native CLI/OAuth credentials separate from API credentials.
- Dify receives scoped context and artifact references, not unrestricted repository access or Hub database credentials.
- Dify retrieval indexes are derived from Global/Project Brain sources and must preserve scope and provenance.
- Git writes, PR publication, merge, and deployment remain Hub/Engineering OS approval-gated actions.

The Dify runtime is optional and separately deployed. Its service, database, secrets, and workflow exports do not belong in this template repository. See [Dify architecture](dify-workflow-orchestration.md) and [adoption plan](dify-implementation-plan.md).
