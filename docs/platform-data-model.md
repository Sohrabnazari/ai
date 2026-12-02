# Platform data model and ownership

Status: conceptual domain model for integration work. This is not a database migration or a claim that the runtime database exists.

## Data planes

| Entity | Owner | Persistence | Important boundary |
|---|---|---|---|
| KnowledgeItem | Global Brain | Git-backed files or Brain store | Global, project, or private scope; provenance required |
| SourceRecord | Global Brain | Immutable source metadata and content reference | Raw source is untrusted input |
| Skill / AgentDefinition / Policy | Global Brain or this repository | Versioned registry and files | Role/policy stays provider-neutral |
| TemplateRelease | This repository | Git tag/release and manifests | Pin exact version/commit |
| Project | Engineering OS | Durable DB record | References repo, project brain, policy, template pin |
| ProjectBrainDocument | Project repository | Git-backed project context | Project owns canonical source |
| Initiative / Task | Engineering OS | Durable DB record | One task state machine |
| TaskDependency | Engineering OS | Durable relation | Acyclic; explicit dependency semantics |
| OwnershipClaim | Engineering OS | Task/run metadata | Exact paths/globs and lease lifecycle |
| Approval | Engineering OS | Append-only decision record | Bound to exact action payload hash |
| Session / RunAttempt | AI Coding Hub | Durable DB record | Immutable provider/model/config snapshot |
| Worker / Workspace | Hub worker manager | Runtime state plus persistent volume | Project isolation and task worktree separation |
| ToolGrant / MCPInvocation | Hub policy gateway | Policy + audit metadata | Project/task scoped, least privilege |
| UsageEvent | AI Coding Hub | Append-only usage ledger | Provider/model, tokens, cost, latency, request ID |
| Artifact | Hub artifact store | Object storage plus metadata | Access checked against project/task |
| AuditEvent | Hub | Append-only event log | Actor, action, target, decision, timestamp, correlation ID |

## Key relationships

```mermaid
erDiagram
  PROJECT ||--o{ INITIATIVE : contains
  PROJECT ||--o{ WORKSPACE : owns
  PROJECT ||--o{ PROJECT_BRAIN_DOCUMENT : references
  INITIATIVE ||--o{ TASK : groups
  TASK ||--o{ TASK_DEPENDENCY : depends_on
  TASK ||--o{ RUN_ATTEMPT : executes_as
  TASK ||--o{ APPROVAL : requires
  RUN_ATTEMPT ||--o{ ARTIFACT : produces
  RUN_ATTEMPT ||--o{ USAGE_EVENT : records
  RUN_ATTEMPT ||--o{ AUDIT_EVENT : emits
  WORKSPACE ||--o{ RUN_ATTEMPT : hosts
  RUN_ATTEMPT ||--o{ MCP_INVOCATION : invokes
```

The relationship diagram is logical. Implementations may normalize or split tables as required, but must preserve the ownership and audit invariants.

## Required record fields

### Project

- Stable ID and display name.
- Canonical Git remote, default branch, and repository trust state.
- Project Brain location and access scope.
- Pinned template release/commit and selected capability packs.
- Allowed providers, MCP/tool policy, verification commands, budget defaults.
- Created/updated timestamps and lifecycle state.

### Task

- Stable ID, project ID, title, requested outcome, priority, status.
- Base commit SHA and target branch.
- Acceptance criteria with stable IDs.
- Explicit owner_files and blocked_by/depends_on relationships.
- Budget, timeout, autonomy policy, allowed commands/tools.
- Current run reference and evidence/artifact references.
- Created/updated timestamps and state-transition history.

### RunAttempt

- Stable ID, task ID, attempt number, immutable config snapshot hash.
- Provider adapter/version, resolved model ID, role, worker/workspace IDs.
- Start/end timestamps, status, exit reason, retry parent.
- Budget allocation/consumption and normalized usage.
- Source commit, resulting branch/commit when present.
- Logs and artifact references.

### Approval

- Stable ID, project/task/run, requested action type.
- Canonical action payload and SHA-256 hash.
- Requesting actor, policy evaluation, approver, decision, reason, timestamp.
- Expiry and invalidation reason.
- Approval is invalid if the action payload hash changes.

### KnowledgeItem

- Stable ID, type, scope (global/project/private), owner project when scoped.
- Title, summary, canonical content reference, tags.
- Source IDs, provenance, observed/created/updated timestamps.
- Confidence, review state, reviewer, and supersedes relation.
- Sensitivity classification and retention policy.

## State and integrity rules

1. Task state is owned by Engineering OS; a provider session cannot independently mark a task complete.
2. A run attempt is immutable after termination; retries create a new attempt.
3. The base commit SHA and generated template/config snapshot are recorded before work starts.
4. Ownership claims expire or are released on terminal state; stale claims require reconciliation.
5. Task dependency graphs reject cycles.
6. Artifact access inherits project/task authorization; unscoped public artifact URLs are forbidden.
7. Usage events are append-only and reconciled with provider response identifiers where available.
8. Audit events record state changes, policy decisions, approvals, and external side effects.
9. Project Brain retrieval cannot cross project boundaries without an explicit grant.
10. Knowledge promotion from project to global scope is a reviewed copy/proposal, never a silent move.

## Storage progression

Start with the simplest storage that satisfies correctness:

- Global Brain: Git-backed Markdown/JSON plus metadata; local keyword search.
- Project Brain: project-local files and ADRs in Git.
- Engineering OS and Hub: PostgreSQL as durable source of truth.
- Queue/cache: Redis/BullMQ only for dispatch/leases, never as the only task state.
- Artifacts: filesystem adapter for local development; S3-compatible object storage for deployment.
- Search: start with PostgreSQL full-text or a replaceable search interface; add embeddings/vector storage only after retrieval evaluations show a measurable need.

SQLite may be used for local prototypes and contract tests, but PostgreSQL is the target for concurrent hub/OS runtime state. Do not create a second database to mirror the same task lifecycle.


## Additional entities for configurable operation

The following entities extend the conceptual model; they do not create a second task source of truth.

| Entity | Owner | Persistence | Invariant |
|---|---|---|---|
| ExecutionProfile | Policy service / Engineering OS | Versioned JSON profile | Operating mode and autonomy are independent |
| AutonomyPolicy | Policy service | Versioned capability rules | Presets are defaults, not grants |
| PolicyBinding | Policy service | Scope-to-policy relation | Scope is organization/project/workflow/task/session |
| PolicySnapshot | AI Coding Hub | Immutable per execution | Captures resolved permissions and source versions |
| PolicyDecision | Policy service / Hub | Append-only decision record | Records allow/deny/approval and reason |
| IntegrationConnection | Integration Gateway | Scoped connection metadata | Credentials remain in secret broker |
| AgentInstallation | Integration Gateway | Provider/version/capability metadata | Capabilities are explicitly negotiated |
| ExternalSession | Integration Gateway | Namespaced external ID mapping | External IDs are unique per connection |
| ExecutionEvent | Hub event store | Idempotent normalized event | Duplicate delivery is safe |
| WorkflowTemplate / WorkflowRun / WorkflowStep | Engineering OS / Hub | Versioned graph and durable run state | Workflow run pins template version |

### Execution policy fields

A policy snapshot records requested and effective operating mode/autonomy, policy IDs and versions from each scope, resolved capability decisions, resource limits, provider/model/adapter identity, repository/base SHA, write scope, budget, and resolution time.

### Integration and execution fields

Execution records include origin (platform, external, or local) and control mode (managed, observed, or attached). A provider external session identifier is namespaced by integration connection. Event ingestion is authenticated and idempotent; terminal execution states cannot move backward due to late events.

### Dashboard projections

Dashboard aggregates are rebuildable projections over Engineering OS task state, evidence, execution events, and usage records. Overall and category progress use declared task sizes and versioned status weights. Agent-reported percentages are not authoritative.
