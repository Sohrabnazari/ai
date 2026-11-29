# AI Native Platform Integration

Status: proposed architecture and delivery alignment for Phase 7. This document extends the existing remote AI hub specification; it does not claim that remote infrastructure or hub services are deployed.

## Purpose

Integrate the Global AI Brain, BrainSystem, Engineering OS, AI Coding Hub, and Remote AI Infrastructure into one coherent platform while preserving the generic scope of this repository.

This repository remains the reusable AI engineering kit. It supplies versioned instructions, provider adapters, capability packs, and contracts. The running hub is a separate runtime product that consumes pinned releases or commits of this kit.

## Architectural planes

The platform has five logical planes. They may share a deployment initially, but their ownership and trust boundaries must remain explicit.

| Plane | Owner | Responsibilities |
|---|---|---|
| Knowledge plane | Global Brain + BrainSystem | Reusable knowledge, memory, engineering standards, skills, policies, agent definitions, retrieval and indexing |
| Engineering control plane | Engineering OS | Task ledger, workflows, dependencies, state machine, policy decisions, verification, approvals and evaluations |
| AI access and coordination plane | AI Coding Hub | Authenticated API, agent dispatch, session lifecycle, MCP access, model gateway interface, workspace coordination and operator access |
| Execution plane | Remote AI Infrastructure / workers | Persistent workspaces, task worktrees, isolated processes, builds, tests, caches and artifacts |
| Inference plane | External or approved local providers | Actual model inference, provider-side authentication, quotas and geographic controls |

Developer clients include local terminals, VS Code, Cursor, Claude Code, Codex, Gemini CLI, Grok Build, OpenCode where supported, and a future web console.

### Ownership boundaries

- Brain owns reusable intelligence; it must remain usable when the remote server is unavailable.
- BrainSystem exposes knowledge and context services; it must not become a second task orchestrator.
- Engineering OS owns engineering workflow truth and task state.
- AI Coding Hub coordinates access and runtime services; it must not duplicate Brain registries or Engineering OS task state.
- Remote infrastructure owns machines, network, storage, deployment, and worker isolation.
- A project repository owns its source code, project-specific context, and generated `.ai/` configuration.
- Providers own inference and provider-side account controls.

Use existing implementations when they satisfy these contracts. Add adapters or interfaces before creating replacement services.

## Logical request flow

1. A developer submits a task from a supported client.
2. The Coding Hub authenticates the user and resolves project policy.
3. Engineering OS validates the task, acceptance criteria, dependencies, write scope, budget, and approval requirements.
4. BrainSystem retrieves only the approved global and project context.
5. The orchestrator selects an agent role and provider adapter using policy, capability, and budget.
6. The execution manager provisions a local or remote workspace and task-specific Git worktree.
7. The provider adapter runs the agent with bounded tools and permissions.
8. The worker returns patches, logs, tool events, exit codes, usage, and test evidence.
9. Independent review and verification run in read-only or separately scoped contexts.
10. The hub pauses for approval before any gated external side effect.

## Local and remote execution

Local execution remains a supported first-class mode.

- Default execution may remain local until a project or task explicitly selects a remote profile.
- Remote execution extends the developer environment; it must not be required for reading the Brain, generating project configuration, or ordinary local development.
- A remote server outage must not prevent local work.
- A disconnected workstation must not terminate a correctly provisioned persistent remote task.
- Execution targets are selected through a provider-independent execution contract, not hardcoded into agent prompts.

Workspace classes:

| Class | Use | Persistence |
|---|---|---|
| Local | Interactive development and trusted local tasks | Developer-managed |
| Persistent remote | Long-running coding tasks and shared remote development | Project checkout and bounded caches persist; task worktrees remain separately managed |
| Ephemeral sandbox | Untrusted repository scripts and high-risk validation | Disposable compute; preserve evidence before cleanup |

Start with Docker/Compose for a single-host deployment. Do not expose the host Docker socket to agents. Evaluate gVisor or Firecracker before untrusted multi-tenant execution. Kubernetes is not a first-release prerequisite.

## Remote server topology

Initial deployment should be a small, self-hosted, separately restartable service set. Actual server region, provider, operating system, capacity, domain, DNS, and firewall state are unknown until the H0 inventory is completed.

| Component | Responsibility | Initial direction |
|---|---|---|
| Private access | Administrative and private service connectivity | Tailscale or WireGuard; choose after server/network audit |
| HTTPS ingress | TLS termination and routing | Caddy |
| Identity | User authentication and authorization | OIDC with project-scoped RBAC |
| Control plane | Projects, tasks, sessions, approvals and audit | TypeScript API service |
| Durable state | Users, projects, tasks, runs, approvals and audit metadata | PostgreSQL |
| Queue | Dispatch, leases and transient coordination | Redis + BullMQ; database remains source of truth |
| Model gateway | Provider routing, aliases, budgets and usage | LiteLLM behind an internal provider-independent interface |
| Worker runtime | Isolated coding execution | Docker/Compose initially |
| Workspace storage | Persistent checkout and task worktrees | Per-project volumes |
| Artifacts | Patches, logs, test reports and evidence | S3-compatible storage or filesystem adapter |
| Observability | Logs, metrics and traces | OpenTelemetry-compatible instrumentation; Prometheus/Grafana as initial options |
| Secrets | Provider credentials and short-lived runtime credentials | Server-side secret manager; select after H0 |

Tailscale/WireGuard and Caddy serve different purposes: private network connectivity is not a replacement for TLS, application authentication, or authorization. Do not expose administrative APIs, SSH, Docker, databases, or worker control endpoints publicly by default.

### Model gateway constraints

- LiteLLM is a candidate implementation, not a platform-level dependency. Keep the hub's internal gateway interface provider-independent.
- Provider API credentials stay server-side and are never copied into project files, prompts, worker images, or logs.
- API-backed model calls and provider-native interactive/headless CLI sessions are separate credential and transport modes.
- Do not assume Claude Code, Codex, Cursor, or another CLI can transparently use one OpenAI-compatible endpoint.
- Validate streaming, tool calls, structured output, cancellation, model selection, usage attribution, and provider-specific authentication against pinned versions.
- A US-hosted proxy changes network egress; it does not guarantee provider-side US inference or remove account, eligibility, rate-limit, or service-term restrictions.
- Use provider-supported geographic controls where available and preserve provider-specific request semantics.
- Gateway budgets and usage accounting may require a separate PostgreSQL-backed gateway database. Do not assume an existing SQLite task ledger satisfies the gateway's storage requirements.

## Agent organization and delegation

Use the AIDA-style organizational pattern without copying a fixed 25-agent catalog. The engineering system should create a small number of narrowly scoped, reusable roles and instantiate them only when needed.

Initial role mapping:

| Role | Responsibility | Model policy |
|---|---|---|
| Sol | Principal advisor, architect, planning and final technical decisions | Opus-class for high-impact reasoning |
| Luna | Execution coordinator, task dispatch, dependency tracking and recovery | Sonnet/Opus-class according to complexity |
| Researcher | Documentation and technical investigation | Haiku-class for bounded research |
| Implementer | Assigned frontend/backend/platform task | Haiku for mechanical work; Sonnet for complex implementation |
| QA / Verifier | Test design, execution and evidence validation | Haiku/Sonnet |
| Security reviewer | Threat analysis, permission and isolation review | Sonnet/Opus |
| Independent reviewer | Read-only code and architecture review | Sonnet/Opus |
| Release manager | Release readiness and deployment coordination | Sonnet/Opus |

Preserve existing provider-specific role aliases and mappings (including Terra, Sol, and Luna where currently used). Agent role IDs, provider IDs, and model IDs must remain separate concepts.

Every agent contract must define:

- One mission and explicit anti-responsibilities.
- Input and output schemas.
- Allowed tools, filesystem scope, network policy and credentials.
- Model-selection policy, budget, timeout and concurrency limits.
- Isolation mode and permitted side effects.
- Wake conditions and escalation rules.
- Evidence required before handoff.

Agents should return concise structured handoffs rather than forwarding entire conversation histories. Use event-driven activation and silence by default. Do not create always-running agents unless a concrete operational requirement justifies them.

## Task lifecycle and approvals

Engineering OS remains the owner of the task state machine. The hub persists runs and side effects against that task identity.

Suggested lifecycle:

`REQUESTED → DISCOVERY → PLANNED → READY → IN_PROGRESS → IMPLEMENTED → VERIFIED → REVIEWED → APPROVED → PR_OPENED → MERGED → RELEASED`

Additional states: `BLOCKED`, `FAILED`, `REJECTED`, and `CANCELLED`.

Every task records project, base revision, acceptance criteria, write scope, dependencies, selected agent/provider/model, budget, timeout, workspace, branch, evidence, and approval history.

Default autonomy is semi-autonomous. Require explicit human approval for:

- Expanding write scope or modifying protected paths.
- Accessing secrets or external systems beyond task grants.
- Installing dependencies or executing commands outside the allowlist.
- Pushing branches or opening/updating pull requests.
- Merging, releasing, deploying, or changing production infrastructure.
- Destructive operations and database migrations.
- Increasing a task budget or switching to a materially different data-handling provider.

Approval must be bound to the exact action payload. If the payload changes, approval expires. Silence is never approval.

## Canonical project configuration

The existing canonical `.ai/` decision remains unchanged.

- `.ai/` is the project-level source of truth for AI engineering configuration.
- `AGENTS.md`, `CLAUDE.md`, and provider-specific files are generated projections/adapters.
- Provider-specific formats remain separate where their capabilities differ.
- Do not copy server secrets, machine-specific infrastructure settings, or user-level provider settings into project repositories.
- The hub pins the kit version/commit, selected packs, provider adapter version, and project policy snapshot for each run.
- Preserve user-owned files and the safe installer's ownership/hash/rollback rules.

## Delivery roadmap

The generic AI engineering kit has seven top-level phases. Phase 7 contains a separate H0-H6 runtime delivery plan; those H milestones are not additional top-level kit phases.

| Top-level phase | Scope | Repository evidence | Status interpretation |
|---|---|---|---|
| 1 | Foundation | `chore/phase-1-foundation` | Foundation branch exists; verify its exact release/merge state |
| 2 | Shared engineering core | PR #1 | Staged implementation |
| 3 | Provider integrations | PR #2 | Staged implementation |
| 4 | Capability pack contracts | PR #3 | Staged implementation |
| 5 | Safe dependency-aware installer | PR #4 | Implementation and tests documented |
| 6 | Installer regression and release safety | PR #5 | Regression suite and CI evidence documented |
| 7 | Remote AI Coding Hub architecture | PR #6 | Architecture and implementation plan; no deployed hub runtime |

PRs #1–#6 are existing review artifacts. Do not treat their existence as proof that the phases are merged or released. Confirm live PR state and CI before reporting release completion.

The hub's runtime milestones:

| Hub milestone | Scope | Exit evidence |
|---|---|---|
| H0 | Infrastructure inventory, provider execution spikes, worker isolation spike and deployment decisions | Inventory, threat model, pinned-version runtime evidence, decision records; no infrastructure deployment |
| H1 | Secure server and control-plane foundation | Authenticated API, OIDC/RBAC, PostgreSQL migrations, audit events, health checks, backup/restore |
| H2 | Worker and workspace runtime | Non-root worker, persistent project checkout, task worktree, resource/egress limits, artifact capture and recovery |
| H3 | Model gateway and first provider adapter | Server-side credentials, hard budgets, usage attribution, streaming and provider contract tests |
| H4 | Orchestration and approvals | End-to-end task lifecycle, dependency/file-scope checks, independent review, evidence gates and approved branch publication |
| H5 | Operator experience | CLI/API operations, status/log/artifact views, budget reporting, alerts and runbooks |
| H6 | Hardening and limited release | Threat-model tests, cross-project isolation, crash recovery, backup/restore and supported operating envelope |

Execution priority: H0 → H1 → H3 → H2 → H4 → H5 → H6. H2 and H3 may be developed in parallel after H1, but model gateway validation is the first user-facing infrastructure milestone. End-to-end orchestration requires both a working gateway/provider adapter and an isolated worker.

## Progress reporting rules

Report three separate measures:

1. **Roadmap coverage:** number of top-level phases with a defined scope (currently 7 of 7).
2. **Review artifacts:** number of phases with an existing branch or PR (currently artifacts exist for Phases 1–7; this is not a merge count).
3. **Implementation/release completion:** derive only from merged code, passing CI, runtime evidence, and accepted exit criteria.

Do not invent a single percentage from PR existence. The current documentation does not provide weighted task sizes or a complete merged/released state, so a defensible overall completion percentage is not yet calculable.

## Explicit non-goals and repository boundary

- Do not implement the running server inside this template repository.
- Do not add credentials, private hostnames, personal server inventory, or deployment secrets.
- Do not create a second Brain, agent registry, task manager, or workflow engine.
- Do not require remote execution for local development.
- Do not claim provider runtime compatibility without pinned-version evidence.
- Do not introduce Kubernetes before the single-host deployment has demonstrated a real scaling need.

The separate hub repository should own API/runtime code, migrations, worker images, deployment manifests, and operational secrets. This repository owns reusable kit contracts and client-side capability packs.
