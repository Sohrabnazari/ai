# Platform API and storage contracts

Status: proposed runtime contracts. These specifications belong to the separate AI Development Platform runtime; this repository stores the reusable contract and validation artifacts only.

Machine-checked form (H1 contracts slice): `schemas/h1-identity.schema.json`, `schemas/h1-audit-event.schema.json`, and the endpoint catalog `registry/h1-control-plane-api.json` with `schemas/h1-control-plane-api.schema.json`. Run `python3 tools/h1_contracts.py`; it fails when this document and the catalog list different endpoints, so change both together. Role names (`owner`, `admin`, `maintainer`, `member`, `viewer`) are proposed here, not defined by the tables below.

## Source-of-truth ownership

| Domain | Authoritative owner | Notes |
|---|---|---|
| Organizations, memberships, project registry | Engineering OS | Tenant/project authorization |
| Tasks, dependencies, milestones, task status | Engineering OS | One task state machine |
| Operating mode and policy bindings | Policy service / Engineering OS | Versioned configuration |
| Effective policy snapshot and decisions | Policy service / Hub | Immutable per execution |
| Sessions, attempts, provider/model routing | AI Coding Hub | Retries create new attempts |
| External connection and session mapping | Integration Gateway | External IDs are namespaced |
| Workspace and worker leases | Worker manager | Runtime state, not task truth |
| Artifacts, logs, patches | Artifact store | Access inherits project/task scope |
| Usage and audit events | Hub ledger | Append-only records |

## Logical database schema

The following is a logical relational model. Names and normalization may change during runtime implementation, but ownership and constraints must remain.

### Identity and projects

- `organizations(id, name, policy_id, created_at)`
- `organization_memberships(organization_id, user_id, role, created_at)`
- `projects(id, organization_id, name, repository_url, default_branch, operating_mode, default_profile_id, policy_id, status, created_at, updated_at)`
- `repositories(id, project_id, provider, remote_url, default_branch, trust_state, connected_at)`
- `integration_connections(id, organization_id, project_id, integration_type, provider_id, external_account_ref, credential_ref, status, capabilities_json, created_at)`

### Tasks and workflows

- `initiatives(id, project_id, title, status, created_at)`
- `tasks(id, project_id, initiative_id, title, description, category, priority, size, status, base_sha, target_branch, owner_files_json, acceptance_criteria_json, requested_profile_id, created_at, updated_at)`
- `task_dependencies(task_id, depends_on_task_id, dependency_type)`
- `workflow_templates(id, organization_id, name, version, definition_json, published_at)`
- `workflow_runs(id, project_id, task_id, template_id, template_version, status, policy_snapshot_id, started_at, finished_at)`
- `workflow_steps(id, workflow_run_id, step_key, status, attempt, input_ref, output_ref, started_at, finished_at)`

Task dependency graphs must be acyclic. Ownership claims and task write scopes must prevent concurrent overlapping writes or serialize them explicitly.

### Policies and approvals

- `execution_profiles(id, organization_id, name, operating_mode, autonomy_level, profile_json, version, created_at)`
- `policy_bindings(id, scope_type, scope_id, policy_id, version, priority, created_at)`
- `autonomy_policies(id, organization_id, name, policy_json, version, created_at)`
- `policy_snapshots(id, execution_id, requested_mode, effective_mode, requested_autonomy, effective_autonomy, scope_versions_json, effective_permissions_json, resolved_at)`
- `policy_decisions(id, execution_id, actor_type, actor_id, action, resource, decision, reason, policy_snapshot_id, created_at)`
- `approval_requests(id, project_id, task_id, execution_id, action_type, payload_hash, payload_ref, status, requested_by, decided_by, decision_reason, expires_at, decided_at)`

A policy binding is scoped to organization, project, workflow, task, or session. The effective permissions are the least-privilege intersection of applicable grants plus mandatory restrictions. Approval requests bind to a canonical action payload hash.

### Executions and integrations

- `agent_installations(id, connection_id, provider_id, installation_scope, version, capabilities_json, status)`
- `executions(id, project_id, task_id, workflow_run_id, origin, control_mode, provider_id, model_id, agent_role, adapter_version, external_session_id, status, base_sha, branch_name, workspace_id, policy_snapshot_id, started_at, finished_at, termination_reason)`
- `execution_events(id, connection_id, execution_id, external_event_id, sequence, event_type, occurred_at, received_at, payload_ref)`
- `workspaces(id, project_id, worker_id, path_ref, status, lease_expires_at, created_at, destroyed_at)`
- `artifacts(id, project_id, task_id, execution_id, artifact_type, object_ref, sha256, size_bytes, classification, created_at)`
- `usage_events(id, project_id, task_id, execution_id, provider_id, model_id, input_tokens, output_tokens, cost_amount, currency, latency_ms, provider_request_id, occurred_at)`
- `audit_events(id, organization_id, project_id, actor_type, actor_id, action, target_type, target_id, decision, correlation_id, payload_hash, created_at)`

Recommended constraints include unique `(connection_id, external_event_id)`, unique `(connection_id, external_session_id)` when present, unique `(execution_id, sequence)` where provider sequence is reliable, immutable terminal run attempts, and append-only audit/usage records.

## REST API

Base path: `/api/v1`. All write operations require authentication, project authorization, request validation, idempotency where retries can duplicate effects, and audit records.

### Projects and dashboard

```http
GET    /projects
POST   /projects
GET    /projects/{projectId}
PATCH  /projects/{projectId}
GET    /projects/{projectId}/overview
GET    /projects/{projectId}/analytics
```

### Tasks and workflows

```http
GET    /projects/{projectId}/tasks
POST   /projects/{projectId}/tasks
GET    /tasks/{taskId}
PATCH  /tasks/{taskId}
POST   /tasks/{taskId}/plan
POST   /tasks/{taskId}/approve-plan
POST   /tasks/{taskId}/dependencies
POST   /tasks/{taskId}/workflow-runs
GET    /workflow-runs/{workflowRunId}
```

### Operating modes and autonomy

```http
GET    /projects/{projectId}/execution-config
PATCH  /projects/{projectId}/execution-config
GET    /tasks/{taskId}/execution-config
PATCH  /tasks/{taskId}/execution-config
GET    /executions/{executionId}/config
POST   /executions/{executionId}/request-permission
GET    /execution-profiles
POST   /execution-profiles
PATCH  /execution-profiles/{profileId}
POST   /policies/resolve
GET    /executions/{executionId}/policy
GET    /executions/{executionId}/policy-decisions
```

### Integrations and sessions

```http
GET    /integrations
POST   /integrations/connections
GET    /integrations/connections
DELETE /integrations/connections/{connectionId}
POST   /integrations/sessions
POST   /integrations/events
POST   /executions/{executionId}/cancel
POST   /executions/{executionId}/resume
GET    /executions/{executionId}
GET    /executions/{executionId}/events
GET    /executions/{executionId}/logs
```

Cancel/resume are exposed only when the execution is managed or the attached adapter advertises the capability. Observed sessions are not controllable.

### Verification, evidence, and approvals

```http
POST   /executions/{executionId}/verify
GET    /tasks/{taskId}/evidence
GET    /tasks/{taskId}/reviews
GET    /approvals
POST   /approvals/{approvalId}/approve
POST   /approvals/{approvalId}/reject
```

Never expose an endpoint that accepts an unrestricted browser-supplied shell command.

## Event streaming

Use Server-Sent Events for execution and project activity streams. Include stable event IDs and replay support:

```http
GET /api/v1/executions/{executionId}/events
Accept: text/event-stream
Last-Event-ID: evt_1024
```

The server must replay events after the cursor, preserve ordering where defined, and send heartbeats. A client reconnect must not lose terminal state or duplicate side effects.

## Task lifecycle and completion

Recommended task lifecycle:

`backlog → planning → ready → queued → in_progress → verification → in_review → awaiting_approval → done`

Additional states: `blocked`, `changes_requested`, `failed`, and `cancelled`.

An execution attempt has its own lifecycle and is not the task lifecycle. A completed agent process does not complete a task.

Task completion requires all configured acceptance criteria to pass, required verification to pass, required review to be approved, required evidence to exist, and every mandatory human approval to be recorded. The server evaluates this condition.

## Dashboard metric contract

- Overall progress: size-weighted task status weights.
- Area progress: same calculation filtered by category/area.
- Status counts: authoritative task counts by current status.
- Agent activity: active execution records grouped by provider and control mode.
- Verification health: latest required verification outcomes, with history drill-down.
- Cost: append-only usage events reconciled by provider request ID where available.
- Approval queue: pending approval requests, grouped by risk/action type.

Metrics must expose their timestamp, filter scope, formula version, and denominator. Progress is a derived projection, not a value agents write.
