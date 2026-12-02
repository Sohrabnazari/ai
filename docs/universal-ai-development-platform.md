# Universal AI Development Platform

Status: product and implementation architecture extension. This specification extends the integrated five-plane architecture; it does not claim that the runtime dashboard, APIs, database, or orchestration services are implemented in this template repository.

## Product objective

Provide one development management platform that can manage projects, observe existing development tools, orchestrate coding agents, and support a complete AI-assisted software lifecycle. Users must be able to adopt it incrementally without replacing their repositories, IDEs, coding agents, CI systems, or established workflows.

The product has four independent configuration dimensions:

1. **Management capabilities:** project registry, tasks, milestones, documentation, dashboard, analytics, approvals, and audit.
2. **Operating mode:** monitoring, orchestration, or hybrid.
3. **Agent/provider selection:** a specific connected tool, an allowed provider set, or capability-based automatic selection.
4. **Autonomy policy:** supervised, semi-autonomous, or highly autonomous, resolved at organization, project, workflow, task, and session scope.

Do not collapse these dimensions into one project setting or provider-specific workflow.

## Operating modes

### Monitoring

The platform observes work started elsewhere. It imports or receives permitted session metadata, Git events, pull requests, CI results, test evidence, and reports. It does not claim control over an external process unless the integration explicitly supports that control.

Typical sources: local companion CLI, IDE extension, provider API/webhook, Git provider, and CI/CD integration.

### Orchestration

The platform owns workflow dispatch. It plans or accepts a plan, schedules work, starts supported agent adapters in isolated workspaces, collects events, verifies results, coordinates reviews, and requests approval for gated operations.

### Hybrid

The platform can orchestrate some work while observing or attaching to developer-initiated sessions and external automation. Both paths normalize into the same task, execution, event, and evidence model.

Monitoring mode is observation-only regardless of the selected autonomy preset. A policy cannot grant execution capabilities that the operating mode does not expose.

## Autonomy presets

Autonomy presets are defaults, not authorization grants.

| Preset | Normal behavior | Human intervention |
|---|---|---|
| Supervised | Agents explore, plan, execute assigned work, test, and report | Approve configured plans, consequential changes, publication, merge, and deployment |
| Semi-autonomous | Agents plan, decompose, execute, test, review, and correct within policy | Handle exceptions, policy denials, high-risk changes, exhausted retries, and protected operations |
| Highly autonomous | Agents manage the permitted lifecycle, including prioritization, delegation, correction, and release preparation | Handle security incidents, policy violations, budget exhaustion, irreversible actions, and explicitly protected operations |

Highly autonomous never means unrestricted. Organization security constraints, project isolation, credential scope, budgets, audit, and protected-operation policies remain mandatory.

## Policy scope and resolution

Policies can be assigned at five scopes:

- Organization: hard maximum capabilities and mandatory controls.
- Project: project defaults and project-specific restrictions.
- Workflow: rules for a workflow template or workflow run.
- Task: task-specific restrictions or approved exceptions.
- Session: the narrowest execution permissions for one agent run.

The effective policy is calculated from all applicable scopes. Child scopes may restrict a parent policy but cannot expand the organization maximum or bypass a mandatory approval. Resolve permissions as capability-level intersections, not by comparing enum labels alone.

Every execution stores an immutable policy snapshot, including source policy versions, requested preset, effective preset, resolved permissions, and the policy decision timestamp. A policy change never silently expands an active session. Permission expansion requires a new authorization decision and, where applicable, a restarted execution.

See [autonomy policy and execution controls](autonomy-policy-and-execution.md).

## Provider independence and existing tools

The platform must support both platform-managed and externally initiated sessions:

- Managed: the platform starts and controls the execution through an adapter.
- Observed: an external tool reports activity; the platform records it but cannot control the process.
- Attached: the platform connects to an existing session and exposes only controls supported by that integration.

Provider identity, model identity, agent role, operating mode, and autonomy are separate fields. Capability negotiation must expose provider limitations rather than pretending all tools support start, resume, cancel, streaming, structured output, or approval callbacks.

See [external agent integration](external-agent-integration.md).

## Core system architecture

```mermaid
flowchart TB
  USER[Developer / Operator] --> UI[Dashboard / Web / CLI]
  UI --> OS[Engineering OS]
  OS --> POLICY[Policy Engine]
  OS <--> CONTEXT[Project Context / Brain]
  OS --> ORCH[Workflow Orchestrator]
  EXT[Existing IDEs / CLIs / CI / Git] --> GATEWAY[Integration Gateway]
  GATEWAY --> REGISTRY[Execution Registry]
  ORCH --> REGISTRY
  REGISTRY --> EVENTS[Normalized Events and Evidence]
  ORCH --> ADAPTERS[Provider Adapters]
  ADAPTERS --> WORKERS[Isolated Workspaces]
  WORKERS <--> REPO[Project Git Repositories]
  EVENTS --> OS
  EVENTS --> DASH[Dashboard Metrics]
  POLICY --> ORCH
  POLICY --> GATEWAY
```

The diagram is logical. Engineering OS owns project/task/approval state. The AI Coding Hub owns session attempts, provider execution, routing, and runtime orchestration. Workers own ephemeral execution environments, not business state. The integration gateway normalizes external activity; it is not a second orchestrator.

## Dashboard requirements

The dashboard should provide a project overview comparable to the supplied XBRL Viewer Board reference, with:

- Weighted overall task progress.
- Counts by lifecycle column: To do, In progress, In review, Done.
- Progress by area/category.
- Task filters and category chips.
- Active managed sessions and observed external sessions.
- Pending human approvals and blocked tasks.
- Verification failures and review findings.
- Agent/provider health, duration, usage, and cost.
- Drill-down from every aggregate into the tasks or executions contributing to it.

Metrics must be derived from authoritative task states, declared task sizes, verification records, and usage events. Do not accept agent-reported completion percentages as authoritative.

Recommended weighted progress:

`progress = sum(task.size * status_weight(task.status)) / sum(task.size)`

The status-to-weight mapping is versioned project configuration. Category progress uses the same formula over tasks in that category. Display both numerator/denominator or task counts and the weighting policy so the chart is explainable.

Dashboard data is a projection. It must be rebuildable from Engineering OS tasks, execution events, evidence, and usage records.

## Workflow model

Workflows are reusable, versioned graphs of steps, conditions, dependencies, retries, approval gates, and evidence requirements. Initial templates should cover feature development, bug fixing, refactoring, dependency upgrades, code review, testing, documentation, security audit, and release preparation.

A workflow run records the exact workflow version, project/task context, agent assignments, effective policy snapshots, step attempts, artifacts, and terminal outcome.

## Runtime repository boundary

This repository remains the reusable distribution plane for contracts, schemas, provider projections, capability packs, and templates. The running dashboard, APIs, database migrations, orchestration runtime, local companion service, worker images, and secrets integration belong in the separately versioned runtime product (preferably `ai-hub`, with Engineering OS services either isolated there or in a separately agreed service).

Do not put runtime credentials, private project data, database state, or production worker code into this public template repository.

## Non-functional requirements

- Durable task and execution state; queue messages are dispatch signals, not the source of truth.
- Idempotent event ingestion and replayable event cursors.
- Tenant/project-scoped authorization for every query and artifact.
- Isolated workspaces, non-root workers, bounded resources, and controlled egress.
- Server-side secret brokering; no secrets in prompts, logs, Git, or artifacts.
- Immutable audit and approval history.
- Independent verification and read-only review contexts by default.
- Explicit provider capability gaps and versioned adapter contracts.
- Recovery from worker, API, queue, and provider failures.
- Observability for task latency, run latency, retries, queue depth, provider errors, cost, and verification outcomes.

## Delivery phases

The eight phases for this product expansion are tracked as U1–U8 in [the machine-readable roadmap](../registry/platform-roadmap.json).

| Phase | Milestone | Scope | Exit condition |
|---|---|---|---|
| 0 | U1 | Product contracts, mode model, policy model, ownership and security boundaries | Schemas and architecture reviewed; mode/autonomy separation validated |
| 1 | U2 | Project/task dashboard and derived progress analytics | Dashboard renders authoritative project/task data with explainable metrics |
| 2 | U3 | Integration gateway, local companion, external session registry | Existing supported tools can register sessions and submit normalized events |
| 3 | U4 | Hierarchical autonomy policy engine and approval decisions | Effective permissions are resolved and audited for every execution |
| 4 | U5 | Managed agent adapters, workspaces, and execution lifecycle | A task can run through a validated adapter in an isolated workspace |
| 5 | U6 | Workflow templates, task decomposition, scheduling, verification, review | End-to-end workflow runs with retries, evidence, and policy gates |
| 6 | U7 | Security hardening, analytics, observability, recovery | Isolation, audit, replay, budgets, and recovery tests pass |
| 7 | U8 | Highly autonomous lifecycle under bounded policies | Autonomous operation passes adversarial and operational release gates |

Phase dependencies and milestone states are maintained in the roadmap registry. These phases are planned runtime work; this PR contributes the architecture, contracts, schemas, and validation foundation only.
