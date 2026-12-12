---
name: review-loop
description: Run approved engineering tickets through isolated Haiku implementation, independent verification, read-only review, evidence, and PR publication under an Opus lead. Use when implementing approved tickets from the review-loop pack, or when the user asks to run tickets through workers, verification and review before a PR.
---

# Review loop

Read `tickets/software-engineering-plan.md`, `tickets/PROJECT.md`, the ticket, and `providers/` for the tool you are running. The source files live in `packs/review-loop/` of `Sohrabnazari/ai`. `copy-into.sh /path review-loop` plants the legacy project-local workflow.

## Claude model policy

| Role | Model | Responsibility |
| --- | --- | --- |
| Main session | Opus | Advisor, engineering lead, planner, scheduler, integration, evidence review, PR publication |
| Ticket worker | Haiku | One approved task in its own worktree |
| Explorer | Haiku | Read-only codebase exploration |
| Test runner | Haiku | Independent verification in the exact task worktree |
| Reviewer | Haiku | Read-only diff review in the exact task worktree |

The project's Claude settings set `model: opus` and force standard subagents to Haiku with `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`; do not use forked or `model: inherit` subagents in this workflow. Launch with `claude --model opus` when you need an explicit override. Check `/model` and `/tasks`. The force setting requires Claude Code v2.1.257 or newer.

## Workflow

1. Opus reads the project lifecycle, repository instructions, architecture, CI, and current state.
2. Opus creates or updates project phases and a Jira-like backlog. Every task needs acceptance criteria, a completion contract, dependencies, verification commands, base SHA, and locked `owner_files`.
3. Opus schedules only dependency-ready tasks with non-conflicting write ownership and side effects. Start with at most three workers by default. This is an Opus policy limit, not a hard Claude Code semaphore; the runtime scheduler must enforce hard caps.
4. One `ticket-worker` Haiku subagent runs per eligible task with `isolation: worktree`. Each task has one worktree and branch. Workers commit locally but do not push or create PRs.
5. A separate test-runner executes required commands against the exact worker worktree and commit. A separate read-only reviewer checks the exact diff against the completion contract, in rounds: fix findings at confidence 75 or above, verify, and review again, at most three rounds before a person decides. A read-only `ticket-security-auditor` also reviews high-risk changes. `python3 .claude/hooks/scope-guard.py` reports files outside `owner_files`.
6. Opus reviews evidence, publishes one PR per task after verification, and updates the board. The human owner approves protected merges.

Write `tickets/<id>.evidence.json` from `tickets/evidence.template.json` using actual command exit codes and the exact commit SHA. A sentence from the builder is not evidence.

Do not set `done` from `implement`. A task is done only after required checks pass on the reviewed commit, evidence exists, Opus reviews it, and the project's human approval/merge policy is satisfied.

## Parallel safety

Two tasks may run together only when their write paths and shared side effects do not conflict. Check ancestor/descendant paths, migrations, package lockfiles, generated outputs, shared APIs/schemas, shared test databases, ports, and external mutable resources. Unknown conflicts fail closed. Each worker gets a separate worktree; worktree isolation is not a security sandbox.

Pushing, PR creation, protected merges, production deployment, destructive actions, and scope/budget expansion remain permission-gated.
