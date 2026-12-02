# Agent Orchestration Contract

Status: proposed contract for Engineering OS and the Remote AI Hub. No production orchestrator is claimed.

## 1. Responsibilities

The orchestrator is the sole owner of task state, scheduling, dependencies, retry policy, execution leases, approval checks and completion decisions.

Agents are workers. They receive bounded task envelopes and return structured reports and artifacts. They cannot independently change authoritative task status, approve their own work or declare completion.

## 2. Immutable execution envelope

Each run receives a snapshot containing:

| Field | Description |
|---|---|
| task_id / run_id | Stable task identity and unique execution attempt |
| project_id / repository | Target project and repository identity |
| base_revision | Commit SHA against which work is planned |
| role | Role contract, not model name |
| provider / model_policy | Allowed provider and selection policy |
| instructions_version | Shared and project instruction versions |
| context_refs | Relevant Global Brain and Project Brain references |
| acceptance_criteria | Verifiable outcomes |
| dependencies | Required task completion and artifacts |
| allowed_paths | Explicit write scope |
| allowed_tools | Command and tool policy |
| workspace_id / branch | Isolated execution location |
| budget / timeout | Hard resource and cost bounds |
| approval_policy | Required human decisions |
| required_checks | Verification commands and evidence |

## 3. Role output contract

A role returns task/run IDs, role, provider, model and runtime version; status (completed, blocked, failed, needs_approval or partial); summary and assumptions; changed paths; commit and branch; acceptance-criterion results; verification commands and exit codes; remaining risks; usage, duration and provider session/request IDs when available.

The orchestrator independently collects Git and command results. An agent report is not sufficient evidence by itself.

## 4. State transitions

| From | To | Guard |
|---|---|---|
| requested | discovery | Repository access and task envelope valid |
| discovery | planned | Findings and acceptance criteria recorded |
| planned | approval_required | Policy requires human plan approval |
| planned | ready | Plan approved or policy permits autonomous planning |
| approval_required | ready | Exact plan revision explicitly approved |
| ready | in_progress | Dependencies satisfied and workspace lease acquired |
| in_progress | verifying | Worker submitted bounded result |
| verifying | reviewed | Required checks and evidence collected |
| reviewed | approved | Independent review passes and gates are satisfied |
| approved | pr_ready | Branch diff and evidence package complete |
| pr_ready | pr_opened | Publication approved and confirmed |
| pr_opened | merged | Merge policy satisfied and GitHub confirms merge |
| merged | released | Release action approved and confirmed |

Any active state may become blocked, failed or cancelled with a reason and audit event. Retry creates a new run; it does not erase prior history.

## 5. Parallelism and workspace ownership

- One independent task uses one branch/worktree.
- Every task declares allowed write paths before implementation.
- Concurrent tasks with overlapping paths are serialized unless a merge coordinator explicitly manages the conflict.
- Shared files such as lockfiles, manifests and global configuration require explicit ownership or serialized integration.
- Worker leases have expiry and heartbeat. A stale worker cannot continue writing after lease revocation.
- Preserve logs, patches and evidence before deleting an ephemeral worker.

## 6. Approval model

Approval records include actor, timestamp, action type, exact action payload hash, task/run IDs, policy version, decision and optional expiry.

Default approval boundaries include scope expansion, secrets/external access, non-allowlisted dependency installation, branch publication, PR creation when configured, merge, release, deployment, destructive operations, production access and infrastructure/security changes.

Approval is invalid if the action payload changes. Timeout or absent response is not approval.

## 7. Evidence and completion

Evidence sources include process exit codes, test/lint/type-check/build results, Git branch/base/commit/diff, CI results, independent review findings, acceptance-criterion verification and approval/audit records.

Completion requires mandatory checks to pass, no unresolved blocking review findings, acceptance criteria to be verified and required approvals to exist. Skipped checks must be permitted by policy and recorded.

## 8. Minimal persistent entities

| Entity | Purpose |
|---|---|
| Project | Repository, policy, default branch and selected kit version |
| Task | Outcome, acceptance criteria, dependencies and state |
| TaskDependency | Directed dependency |
| AgentRole | Role contract and capabilities |
| Run | Immutable execution attempt and runtime identity |
| Workspace | Local/remote isolated checkout |
| Artifact | Patch, log, report, test output or evidence |
| Review | Independent decision and findings |
| Approval | Human decision bound to action payload |
| UsageEvent | Provider/model usage, latency and cost |
| TaskEvent | Append-only state transition and audit history |
| KnowledgeLink | References between task evidence and Brain knowledge |

PostgreSQL is the proposed authoritative store for live Hub/Engineering OS records. Markdown remains useful for human-authored project knowledge and exported reports. Do not make Markdown and a database independently authoritative for the same live task state.

## 9. Operational requirements

- Idempotent task dispatch and action handling.
- Durable state across API/worker restarts.
- Retry limits, backoff, cancellation and timeout.
- Per-user, project and task budgets and concurrency limits.
- Append-only audit events for transitions and side effects.
- Credential redaction and no secrets in prompts, logs, artifacts or project files.
- Metrics for queue age, worker health, provider errors, duration, retries and cost.
- Tested backup and recovery.

## 10. Implementation order

1. Validate existing task/agent/evidence contracts against this envelope.
2. Define versioned API and state-transition schema.
3. Implement durable task/run records and audit events.
4. Add one provider adapter and one isolated worker.
5. Add approval-bound action execution.
6. Add independent review and evidence gates.
7. Add scheduling, parallelism and operator dashboard.
