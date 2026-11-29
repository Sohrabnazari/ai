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

This repository remains the generic source of templates and contracts. The hub pins a kit version/commit per project, installs selected packs into the target checkout, and snapshots instruction versions, pack versions, provider adapter versions, and project policy for each run. Runtime tickets, tasks, workspaces, and artifacts remain in the target repository or hub data store. The production-engineering pack is a future client-side capability pack, not the hub server implementation.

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


## Platform integration: Brain, Engineering OS, Coding Hub, and infrastructure

The remote hub is part of a larger AI Native Engineering Platform. Keep five logical planes distinct even if the first deployment runs on one host:

1. Knowledge plane: Global Brain and BrainSystem own reusable knowledge, memory, skills, policies, agent definitions, retrieval, and project-context interfaces.
2. Engineering control plane: Engineering OS owns task state, workflow definitions, dependencies, approvals, verification, and evaluations.
3. AI access and coordination plane: the Coding Hub owns authenticated access, agent dispatch, session lifecycle, MCP access, model-gateway interface, workspace coordination, and operator APIs.
4. Execution plane: remote infrastructure and workers own persistent workspaces, task worktrees, isolated processes, builds, tests, caches, and artifacts.
5. Inference plane: approved external or local providers own actual inference and provider-side account/geographic controls.

The hub consumes the Brain and Engineering OS through versioned interfaces. It must not introduce a second agent registry, knowledge database, task ledger, or workflow engine when an existing service already satisfies the contract.

### Local-first execution

Local execution remains a supported first-class mode. Remote execution extends the workstation; it is not required for Brain access, template generation, or ordinary local development. A remote server outage must not block local work. A disconnected workstation must not terminate a correctly provisioned persistent remote task.

Use explicit execution profiles (local, persistent remote, ephemeral sandbox). Keep task worktrees disposable even when the project checkout and dependency caches persist.

### Infrastructure integration defaults

The initial deployment may use private access through Tailscale or WireGuard, Caddy for HTTPS ingress, OIDC/RBAC for identity, PostgreSQL for durable hub state, Redis/BullMQ for transient dispatch, LiteLLM behind an internal provider-independent gateway interface, Docker/Compose for initial workers, and OpenTelemetry-compatible observability.

These are candidates subject to H0 inventory and technical validation, not permission to deploy them blindly. Actual server region, provider, OS, capacity, domain, DNS, firewall, existing services, and available storage must be discovered before deployment.

A US-hosted reverse proxy changes network egress; it does not prove US-side provider inference or bypass provider eligibility, geographic, rate-limit, or service-term restrictions. Use provider-supported geographic controls where available.

### Agent organization

Use narrow agent roles inspired by the AIDA pattern, not a fixed catalog of always-running bots. Sol is the principal advisor/architect; Luna coordinates dispatch, dependencies, progress, and recovery. Preserve existing Terra/Sol/Luna provider mappings where they already exist. Specialist roles should have explicit mission, anti-responsibilities, input/output contracts, tool permissions, model policy, budgets, wake conditions, and evidence requirements.

The default remains event-driven and semi-autonomous. Require human approval for scope expansion, secret access, external side effects, push/PR, merge, release, deployment, destructive operations, and infrastructure changes. Approval is bound to the exact action payload.

See [the complete platform integration and roadmap](ai-native-platform-integration.md) for ownership, request flow, task lifecycle, progress reporting, and the mapping between the seven kit phases and the H0-H6 hub milestones.
