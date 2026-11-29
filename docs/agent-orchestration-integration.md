# Agent orchestration integrations

Status: research and integration contracts only. No upstream runtime has been deployed or connected.

## Purpose

Evaluate four external projects as replaceable components of the AI Native Software Engineering platform:

- Loop Engineering — recurring engineering operations.
- Open SWE / Robin — asynchronous coding execution.
- Agent Squad — intent routing and specialist dispatch.
- Ruflo — coding-agent harness, hooks, and MCP integration.

## Platform mapping

```mermaid
flowchart TB
  USER[Developer / Operator] --> OS[Engineering OS]
  BRAIN[Global Brain + Project Brain] --> OS
  OS --> HUB[AI Coding Hub]
  HUB --> ROUTER[Optional Agent Squad router]
  HUB --> LOOPS[Loop Engineering patterns]
  HUB --> EXEC[Open SWE / coding runtime adapter]
  HUB --> HARNESS[Optional Ruflo harness adapter]
  EXEC --> WORKER[Isolated worker / worktree]
  WORKER --> REPO[Project Git repository]
  WORKER --> EVIDENCE[Patch, logs, checks, artifacts]
  EVIDENCE --> OS
```

This is candidate placement, not implemented connectivity. The Hub remains the policy/orchestration boundary. Engineering OS owns task state and approvals. Brain systems own scoped knowledge. Workers own execution workspaces only.

## Integration contract

Every adapter receives a bounded task envelope containing:

- task_id and project_id from Engineering OS;
- base_commit and target repository/workspace reference;
- acceptance criteria and required verification commands;
- owner_files or another explicit write scope;
- allowed tools, network policy, credential grants, budget, timeout, and cancellation token;
- immutable run configuration and adapter version references.

Adapters emit normalized execution events: run.started, run.progress, run.artifact.created, run.check.completed, run.blocked, run.cancelled, run.failed, and run.completed.

These events do not independently mutate Engineering OS task state. The Hub validates and records them; Engineering OS applies state transitions under its state machine and approval policy.

A completed run returns source/base commit, patch or branch reference, changed paths, check commands and exit codes, artifact references, failure/retry/cancellation data, human interventions, provider/model/runtime versions, and usage/cost where available.

## Candidate-specific first spikes

| Candidate | Adapter responsibility | First spike |
|---|---|---|
| Loop Engineering | Trigger bounded recurring tasks and normalize reports/actions | Daily report-only repository health loop |
| Open SWE / Robin | Create isolated coding run and return patch/evidence | One issue-to-patch flow with restricted GitHub access |
| Agent Squad | Classify intent and return specialist route/plan | Compare with a small deterministic router |
| Ruflo | Expose selected host-agent/MCP capabilities behind explicit grants | Plugin-only or MCP-only disposable sandbox |

## Security and control requirements

- Least-privilege GitHub/Jira scopes and task-specific credentials.
- No host home directory, SSH keys, cloud credentials, or Docker socket in coding workers.
- Restrict network egress and writable paths; use non-root isolated workers.
- Set concurrency, timeout, token/cost budget, cancellation, retry, and cleanup limits.
- Keep secrets out of prompts, logs, artifacts, and project configuration.
- Require human approval for push, PR publication, merge, release, deployment, production access, destructive actions, and budget/scope expansion.
- Record adapter version, upstream commit, model/provider, policy snapshot, and audit events.
- Keep memory writes and project-to-global knowledge promotion behind provenance and review.

## Five-phase delivery and progress

| Phase | Scope | State |
|---|---|---|
| 1 | Research and evidence baseline | Complete |
| 2 | Integration contracts and ownership | Complete |
| 3 | Adapter spikes | Planned |
| 4 | Controlled engineering pilot | Planned |
| 5 | Adoption and hardening decision | Planned |

```mermaid
xychart-beta
  title "Agent orchestration workstream phase status"
  x-axis ["Complete", "Planned"]
  y-axis "Phases" 0 --> 5
  bar [2, 3]
```

Current progress is **2 of 5 phases (40% by phase count)**. This is not effort-weighted completion. Research and contract artifacts are present; adapter execution, benchmark runs, and production adoption remain unimplemented.

## Relationship to the platform roadmap

The base branch's platform roadmap tracks 31 milestones: 1 merged, 6 represented by open draft PRs, 7 active on implementation branches, and 17 planned. This five-phase integration workstream is tracked separately so research artifacts are not counted as completed runtime milestones.

The Remote AI Hub H0 provider/worker validation gate remains in force. An Open SWE prototype must not be treated as proof that worker isolation or provider execution is production-ready.

## Recommendation

Start with Loop Engineering in report-only mode and one Open SWE sandboxed issue-to-patch spike. Evaluate Agent Squad only if a custom router is insufficient. Keep Ruflo in a disposable sandbox until its permission and memory overlap are understood. Do not combine all four in the first pilot.
