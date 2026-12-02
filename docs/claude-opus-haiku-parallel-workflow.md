# Claude Code: Opus-led engineering with parallel Haiku workers

## Decision

The default Claude Code operating model is:

- **Main session: Opus.** The persistent engineering lead, advisor, planner, scheduler, integration owner, and final evidence reviewer.
- **Subagents: Haiku.** Every normal subagent is forced to Haiku by `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`; the ticket worker also declares `model: haiku` explicitly. This workflow does not use forked or `model: inherit` subagents, which can retain the parent model.
- **One ticket worker per task.** Each implementation worker uses `isolation: worktree`, receives one approved task, and owns one task branch/worktree.
- **Independent verification.** A separate read-only reviewer and a separate test-runner inspect the worker's worktree. The Opus lead checks the evidence.
- **One task, one PR by default.** The Opus lead publishes a PR only after verification and review. Workers do not push or merge.

Launch the lead explicitly when needed:

```bash
claude --model opus
```

The project settings also set `model: opus`, `worktree.baseRef: head`, and force all subagents to Haiku. Confirm the active model with `/model`; confirm worker models and active work with `/tasks`. The force setting requires a Claude Code version that supports `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` (v2.1.257 or newer).

## Why this corrects the previous configuration

The old template used `model: sonnet` plus an `advisorModel: opus` field. `advisorModel` is a supported Claude Code setting, but it is a personal, user-level preference that `/advisor` saves in the user's own settings. A pack or installer should not set it for a project, and with an Opus main session a second Opus advisor adds nothing. The new configuration makes the actual main session Opus and all spawned subagents Haiku. There is no separate Opus subagent because the force-Haiku setting intentionally overrides every subagent model.

## Execution flow

1. Opus reads project instructions, lifecycle, repository state, existing architecture, and CI/test commands.
2. Opus chooses applicable lifecycle phases and creates an approved Jira-like backlog.
3. Each task receives acceptance criteria, dependencies, verification profile, base SHA, and a locked `owner_files` list.
4. Opus selects up to three independent tasks initially. It checks file/path overlap and shared side effects before starting workers.
5. Opus launches one `ticket-worker` subagent per eligible task. Each worker runs in a Claude-managed worktree based on the parent session's current HEAD.
6. Each worker implements only its assigned scope, runs targeted tests, commits locally, and reports its worktree path, branch, SHA, files, and exit codes.
7. Opus runs a separate test-runner and read-only reviewer against each task worktree. Failed checks or findings return the task to the worker for a bounded fix cycle.
8. Opus confirms evidence, pushes the task branch, and opens one PR per task when the repository's PR command is configured and the required permission is granted.
9. The human reviews and approves merge. No worker merges or deploys.

## Task contract

Each ticket must include:
- `id`, `type`, `parent`, `project`, `phase`, `epic`, `story`
- `outcome`, acceptance criteria, priority, size, risk
- `depends_on` and `blocked_by`
- `owner_files` and prohibited paths
- base branch and base commit SHA
- verification profile and exact commands
- execution model, worker role, worktree/branch
- evidence path, PR URL, approval policy

The ticket hierarchy is initiative/project → epic → story → task → subtask. Bugs, spikes, tests, and chores are explicit task types.

## Concurrency rules

- Start only tasks whose dependencies are complete.
- Start with a policy limit of three concurrent implementation workers; tune upward only after observing conflict rate, memory/CPU pressure, test contention, and review capacity. Claude Code does not provide a hard semaphore through this settings field, so strict enforcement belongs in the separate orchestration runtime.
- Write ownership claims must not overlap. Parent/child paths overlap too.
- File disjointness alone is not enough: serialize tasks that share migrations, package lockfiles, generated outputs, public API contracts, central configuration, test databases, ports, or external mutable resources.
- Unknown ownership or shared side effects fail closed.
- Each task worker gets its own worktree. Never let two workers share a worktree.
- Use `worktree.baseRef: head` so task worktrees start from the current approved parent HEAD, not an unrelated default branch.
- If a task needs a file outside `owner_files`, it must stop and request a scope change. Opus updates the plan and rechecks conflicts before rescheduling.

Read-only fan-out beyond these writers, and opt-in agent teams, are in the [claude-parallel-max pack](../packs/claude-parallel-max/policy.md). It does not raise this writer limit.

## Completion and evidence

A worker's report is a claim, not proof. Evidence must include:
- task ID, provider/model, worktree, branch, base SHA, commit SHA
- changed files and acceptance criteria results
- exact verification commands, exit codes, test summary, and artifacts
- reviewer findings and their resolution
- PR URL and CI status when available

A task is not `done` until required checks pass on the reviewed commit, evidence exists, the Opus lead has reviewed it, and the configured human approval/merge policy is satisfied. Preserve failed and retried executions.

## Safety boundaries

- No force-push, hard reset, destructive cleanup, secret reads, or unapproved network access.
- No direct commits to protected/default branches.
- Workers do not push, create PRs, merge, deploy, or expand scope.
- Opus may prepare PRs; pushing and PR creation remain subject to project permission prompts.
- Production deployment, destructive operations, policy exceptions, and protected merges require human approval.
- Git worktree isolation protects concurrent edits; it is not a security sandbox. Use OS/container sandboxing and least-privilege permissions for untrusted code.

## Six delivery phases for this workflow

| Phase | Scope | Exit evidence |
|---|---|---|
| 1 | Repository and contract audit | Existing pack/installer boundaries documented |
| 2 | Lifecycle and Jira-like task model | 15-stage lifecycle and task contract |
| 3 | Claude model routing and worker roles | Opus main session, forced Haiku subagents, isolated worker |
| 4 | Parallel execution and ownership safety | Worktree, dependencies, concurrency and conflict rules |
| 5 | Independent verification and PR gates | Evidence, review, PR, human merge policy |
| 6 | Installer, regression, and provider validation | Pack validator and installer CI passed; live Claude Code smoke test remains pending |

Phases 1–5 are complete. Phase 6's pack validation and safe-installer CI checks have passed; a real Claude Code smoke test remains pending. The three-worker limit is an Opus orchestration policy, not a hard runtime-enforced semaphore. The future Engineering OS scheduler must enforce hard concurrency limits. This is an artifact-delivery progress measure, not proof of production runtime readiness.

## Ownership boundaries

This repository distributes reusable instructions, agents, workflows, schemas, packs, and safe installer mappings. Target project tickets and generated execution evidence live in the target repository. The Engineering OS/AI Coding Hub runtime, durable task database, scheduler, worker fleet, and dashboard remain separate runtime concerns.
