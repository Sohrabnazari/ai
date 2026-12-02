# LangGraph.js workflow integration contract

Status: proposed TypeScript adapter contract. No runtime dependency or production graph is introduced by this repository change.

## Purpose

Define the smallest safe seam for evaluating LangGraph.js inside the AI Coding Hub without transferring ownership of tasks, model routing, credentials, tools, workspaces, or approvals to the framework.

## Adapter boundary

The orchestrator exposes a replaceable interface:

- WorkflowEngine.start(input) starts one immutable run attempt.
- WorkflowEngine.resume(runId, checkpointId, decision) resumes a paused execution with a validated decision.
- WorkflowEngine.cancel(runId, reason) requests cancellation.
- WorkflowEngine.getStatus(runId) returns normalized run state and checkpoint references.

The custom SQLite-backed engine remains the reference implementation. A LangGraph.js implementation is an optional adapter, not a mandatory dependency.

## Typed input snapshot

Every start request must contain:

| Field | Meaning |
|---|---|
| task_id | Engineering OS task identifier |
| project_id | Project scope identifier |
| run_id / attempt_id | Immutable Hub execution identifiers |
| base_commit_sha | Exact repository revision used for the run |
| acceptance_criteria | Versioned criteria copied from the approved task snapshot |
| owner_files | Approved repository-relative write scope |
| workspace_grant_id | Existing worker/workspace authorization |
| execution_profile_id | Resolved model/runtime profile from the custom router |
| budget_id / deadline | Enforced budget and timeout references |
| policy_snapshot_hash | Immutable permissions and tool-policy snapshot |
| approved_plan_ref | Required before implementation begins |

Do not place raw credentials, private keys, provider tokens, or unrestricted environment values in this input or in graph state.

## Proposed graph

~~~mermaid
flowchart TD
  A[Validate task and immutable run snapshot] --> B[Retrieve scoped Brain and project context]
  B --> C[Classify risk and prepare plan]
  C --> D{Plan approval recorded?}
  D -- No --> E[Interrupt and wait for Engineering OS decision]
  E --> D
  D -- Yes --> F[Acquire/verify workspace and path ownership]
  F --> G[Execute bounded Claude Code CLI task]
  G --> H[Collect patch, logs, usage, and artifacts]
  H --> I[Run deterministic verification]
  I --> J[Independent read-only review]
  J --> K{Criteria and evidence pass?}
  K -- No --> L[Retry decision / create new run attempt]
  L --> G
  K -- Yes --> M{Publication approval recorded?}
  M -- No --> N[Interrupt and wait for Engineering OS decision]
  N --> M
  M -- Yes --> O[Publish branch / create PR through approved adapter]
  O --> P[Report evidence and terminal run result]
~~~

This is a reference flow, not a claim that these nodes are implemented.

## Node contracts

| Node | Reads | Writes / side effects | Required gate |
|---|---|---|---|
| Validate snapshot | Task/run/policy snapshot | Validation result | Reject stale base SHA or policy hash |
| Retrieve context | Scoped Brain and Project Brain | Source references | Authorization before retrieval |
| Plan | Acceptance criteria, context, risk | Plan artifact and criteria mapping | No implementation before approval |
| Plan approval | Engineering OS approval | Decision reference | Human approval bound to plan hash |
| Workspace grant | Ownership claim and worker lease | Workspace reference | Reject overlapping or expired write claims |
| Execute | Approved plan, workspace grant, execution profile | Patch, logs, tool events, usage | Claude Code CLI adapter enforces timeout, budget, and tool policy |
| Verify | Patch and acceptance criteria | Exit codes and test artifacts | Exact commands and results recorded |
| Review | Diff and verification evidence | Findings and disposition | Separate read-only reviewer |
| Publication approval | Proposed branch/PR payload | Approval reference | Action hash must match current payload |
| Publish | Approved payload | Branch/PR URL and audit event | No merge/deploy capability in initial pilot |
| Report | Run/evidence/artifact references | Normalized result | Engineering OS owns task transition |

## State ownership

The graph state is a resumable execution envelope, not the canonical domain database.

| Data | Source of truth | Graph representation |
|---|---|---|
| Task status, dependencies, criteria | Engineering OS | IDs and immutable task snapshot |
| Approval decisions | Engineering OS | Approval IDs and payload hashes |
| Run attempts, usage, audit, artifacts | AI Coding Hub | IDs and references |
| Workspace and path leases | Worker manager / Engineering OS | Grant and lease references |
| Brain documents | Brain / project repository | Authorized source references and bounded context |
| Checkpoint state | Selected workflow checkpoint adapter | Internal execution state only |

A graph must not mark an Engineering OS task complete directly. It submits evidence and a proposed transition; the OS validates the transition.

## Pause, retry, and recovery rules

1. Use an interrupt only to pause for a real external decision or missing required input.
2. Persist a checkpoint before and after each non-idempotent side effect.
3. Every side effect carries an idempotency key tied to run_id, attempt_id, node ID, and action payload hash.
4. A resumed graph must revalidate approval expiry, policy snapshot, workspace lease, base SHA, and action hash.
5. A retry creates a new immutable run attempt and records its parent attempt and failure reason.
6. Cancellation and timeout are terminal run outcomes unless the operator explicitly starts a new attempt.
7. A stale worker or expired fencing token cannot write, even if a graph resumes successfully.
8. Recovery must not repeat a successful publication or other external side effect.

## Model and provider execution

- The custom orchestrator selects the execution profile before graph start.
- The first prototype uses the existing Claude Code CLI adapter inside a bounded node.
- The graph does not call an Anthropic API model integration by default.
- API-backed model adapters require a separate credential mode and explicit budget approval; a Claude subscription is not an Anthropic API key.
- Provider-specific capabilities and errors remain visible in the normalized result; do not flatten them into misleading common behavior.

## Persistence progression

- Local evaluation: compare the current SQLite workflow state with a LangGraph checkpoint adapter without duplicating task state.
- Remote runtime: use PostgreSQL as the durable OS/Hub source of truth after H1; checkpoint storage must reference canonical task/run IDs.
- Do not introduce Redis as the only source of truth. It may be used for dispatch/queueing after the state model is stable.

## Acceptance criteria for a prototype

- Resume after process restart from a persisted checkpoint.
- Interrupt for plan approval and publication approval, then resume only with a valid OS approval.
- Reject stale approval hashes, expired workspace leases, changed base SHA, and denied tools.
- Retry without duplicating already-completed side effects.
- Record run IDs, attempt IDs, model/runtime identity, timings, usage, artifacts, and verification evidence.
- Keep task status, approval records, and usage ledgers in their existing owners.
- Run with the existing Claude Code CLI path and no additional paid model/API provider.
