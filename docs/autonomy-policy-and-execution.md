# Autonomy policy and execution controls

Status: normative policy architecture for the AI Development Platform. Runtime enforcement is implemented in the separate platform runtime, not in this template repository.

## Separate operating mode from autonomy

Operating mode answers **what the platform is allowed to do as a product path**:

- `monitoring`: observe and record external work; no agent dispatch or workspace mutation.
- `orchestration`: platform-managed dispatch and lifecycle.
- `hybrid`: both managed dispatch and permitted external-session observation/attachment.

Autonomy answers **how much decision-making may be delegated within that path**:

- `supervised`
- `semi_autonomous`
- `highly_autonomous`

Provider selection answers **which tool performs work**. These dimensions must be stored and evaluated independently.

## Preset behavior

| Capability | Supervised | Semi-autonomous | Highly autonomous |
|---|---|---|---|
| Explore and summarize | Automatic | Automatic | Automatic |
| Draft plan | Automatic | Automatic | Automatic |
| Approve routine plan | Human | Automatic within policy | Automatic within policy |
| Decompose tasks | Human approval | Automatic within limits | Automatic within limits |
| Start implementation | Human/approved dispatch | Automatic within policy | Automatic within policy |
| Run allowlisted tests | Automatic | Automatic | Automatic |
| Agent code review | Automatic | Automatic | Automatic |
| Correct findings | Human/approved dispatch | Automatic within retry budget | Automatic within retry budget |
| Publish branch/PR | Human approval by default | Policy-dependent, explicit grant | Policy-dependent, explicit grant |
| Merge | Human approval by default | Human approval by default | Only if explicitly granted by organization and repository policy |
| Staging deployment | Human approval by default | Policy-dependent | Policy-dependent |
| Production deployment | Human approval by default | Human approval by default | Human approval by default unless a separately reviewed organization policy explicitly authorizes a narrow, reversible deployment class |
| Change security policy or expand own permissions | Never self-authorized | Never self-authorized | Never self-authorized |

Presets are starting configurations. A project can make review stricter, require a human plan approval, or permit a narrow low-risk operation automatically. The organization policy remains the maximum boundary.

## Scope hierarchy

`organization → project → workflow → task → session`

For every capability, calculate the effective decision from:

1. Organization hard limits and mandatory approvals.
2. Project allowlist and risk profile.
3. Workflow-specific capabilities.
4. Task-specific requested scope.
5. Session-specific grants and resource limits.

The effective policy is the least-privilege intersection of applicable grants, plus the union of mandatory restrictions. A child policy cannot grant a capability denied by a parent. An administrator may change a parent policy through an audited configuration action; that does not retroactively authorize an existing session.

## Capability-based policy

Do not enforce permissions by checking only `autonomyLevel === "highly_autonomous"`. Evaluate named capabilities, including:

- `project.read`, `repository.read`, `repository.write`
- `task.plan`, `task.decompose`, `agent.dispatch`
- `workspace.create`, `workspace.exec_allowlisted`
- `git.branch.create`, `git.push`, `pull_request.create`
- `pull_request.merge`, `release.create`
- `deployment.staging`, `deployment.production`
- `secrets.request_scoped`, `mcp.invoke`
- `budget.increase`, `policy.modify`

Each capability has a decision: deny, allow, or require approval. The policy engine records the evaluated subject, resource, action, scope chain, policy versions, decision, and reason.

## Approval semantics

An approval is bound to an exact canonical action payload and its SHA-256 hash. The payload includes the target repository, branch/base SHA, changed-file set or patch digest where relevant, requested operation, environment, and parameters.

Approval becomes invalid if the payload changes, the base revision changes materially, the approval expires, or the policy version invalidates it. Re-request approval rather than reusing a stale decision.

Approval requests are durable records with requester, approver, decision, reason, timestamps, expiry, and invalidation reason. An agent cannot approve its own action or modify the audit record.

## Session snapshots and policy changes

At session creation, persist:

- Requested operating mode and autonomy preset.
- Effective operating mode and autonomy preset.
- Policy IDs and versions from every scope.
- Fully resolved capability decisions and resource limits.
- Agent/provider/model identity and adapter version.
- Repository, base commit, workspace, and allowed write scope.
- Budget, timeout, retry count, and data classification.

A running session uses its immutable snapshot. A newly restrictive emergency policy can revoke credentials, cancel a session, or deny future operations immediately. Expanding permissions requires explicit authorization and a new snapshot; never silently mutate an active snapshot.

## Risk-based approval gates

Always consider approval or hard denial for:

- Production access, deployment, and irreversible data changes.
- Secret access outside a scoped credential broker.
- Repository-wide or cross-project write scopes.
- Destructive commands and untrusted scripts.
- Changes to authentication, authorization, cryptography, security policy, or audit.
- Budget, scope, concurrency, or permission expansion.
- Merge/release actions not explicitly granted by organization policy.

Risk classification is a signal, not an authorization source. A low model confidence score cannot grant permission; a high confidence score cannot bypass policy.

## Example profile

```json
{
  "id": "hybrid-semi-autonomous",
  "operating_mode": "hybrid",
  "autonomy_level": "semi_autonomous",
  "agent_selection": {
    "strategy": "capability_based",
    "preferred_providers": ["codex", "claude-code", "opencode"]
  },
  "limits": {
    "max_parallel_agents": 3,
    "max_retries": 2,
    "timeout_minutes": 60,
    "max_cost": 20,
    "currency": "USD"
  },
  "approvals": {
    "plan": "automatic_within_policy",
    "review": "human_on_exception",
    "git_push": "approval",
    "pull_request_create": "approval",
    "merge": "approval",
    "staging_deploy": "approval",
    "production_deploy": "approval"
  }
}
```

The example is a reusable profile, not a grant that overrides organization/project policy.

## Required invariants

1. Monitoring mode cannot dispatch agents or mutate workspaces.
2. No child scope can exceed an organization maximum.
3. Agent/model identity never implies permissions.
4. No agent can modify its own policy or approve its own privileged action.
5. Every execution has an immutable policy snapshot.
6. Every privileged decision is auditable.
7. Every approval binds to an exact action payload.
8. Policy revocation can stop future actions and revoke scoped credentials.
9. Production permissions are denied by default.
10. A provider limitation is treated as unsupported, not emulated unsafely.
