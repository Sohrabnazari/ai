# AI-assisted development orchestrator

Status: contract-first foundation for a small coding-agent orchestrator. This document defines the four runtime modules; it does not claim that their runtime implementation exists in this template repository.

## Goal

Turn one development request into a small dependency-aware task plan, run independent coding tasks concurrently in isolated Git worktrees, execute project checks, and return reviewable branches/PRs.

Keep the first version deliberately small:

- One primary advisor: Claude Opus.
- Haiku for every delegated task worker.
- Four independent modules: Agent Router, DAG Scheduler, Agent Runtime, Workspace Manager.
- Claude Code is the first runtime adapter.
- Git worktrees provide task isolation.
- Existing Engineering OS task and evidence contracts remain authoritative.
- Start with a concurrency limit of three workers; make it configurable.
- Human approval remains required before publishing branches or opening/updating PRs.

No Jira integration, dashboard, distributed queue, Kubernetes, multi-tenant control plane, or new task state machine is part of this foundation.

## Module boundaries

| Module | Owns | Does not own |
|---|---|---|
| Agent Router | Role-to-provider/model selection and routing policy | Task status, scheduling, Git worktrees |
| DAG Scheduler | Dependency validation, ready-task selection, concurrency, retry decisions | Model selection, process execution, Git operations |
| Agent Runtime | Provider CLI/SDK process lifecycle, events, logs, exit status, cancellation | Task authority, dependency graph, workspace creation |
| Workspace Manager | Git worktree/branch creation, base SHA, changed-file inspection, safe cleanup | Agent prompts, model selection, task lifecycle |

The modules communicate through the contracts in [core/contracts](../core/contracts/). They must not reach into one another's internal state.

## Default routing profile

| Responsibility | Provider | Model |
|---|---|---|
| Primary advisor and planner | Claude Code | `opus` |
| Every delegated implementation task | Claude Code | `haiku` |
| Delegated test, verification, and documentation tasks | Claude Code | `haiku` |
| Final arbitration and plan/scope decisions | Primary advisor | `opus` |

The Opus advisor creates and approves the plan, assigns bounded work, and resolves ambiguity. Haiku workers receive one task at a time with explicit acceptance criteria, owner files, dependencies, and test commands. A worker cannot expand its own scope or mark the canonical task complete.

Do not silently substitute another model if Opus or Haiku is unavailable. Mark the run blocked and report the missing capability.

## Execution flow

```mermaid
flowchart TD
  REQUEST[Development request] --> ADVISOR[Opus advisor: inspect and plan]
  ADVISOR --> PLAN[Task plan using existing task contract]
  PLAN --> ROUTER[Agent Router: assign Haiku workers]
  ROUTER --> DAG[DAG Scheduler: validate dependencies and ready tasks]
  DAG --> WORKSPACE[Workspace Manager: one worktree per task]
  WORKSPACE --> RUNTIME[Agent Runtime: run Claude Code Haiku]
  RUNTIME --> CHECKS[Run required checks and collect evidence]
  CHECKS --> ADVISOR_REVIEW[Opus advisor: review results]
  ADVISOR_REVIEW --> PR[Human-approved branch / PR publication]
```

The scheduler dispatches only tasks whose dependencies are complete. It may run up to three ready tasks concurrently, provided their declared write scopes do not overlap. Conflicting tasks are serialized rather than allowed to edit the same files.

## Minimal contracts

### Agent Router

Input: task, requested role, project policy, available provider capabilities.

Output: provider, exact model ID, role, permitted tools, and routing reason.

Default: advisor = Opus; every delegated worker role = Haiku.

### DAG Scheduler

Input: one execution plan containing task IDs, dependencies, owner files, and verification requirements.

Output: validated DAG and the next ready tasks, bounded by the configured concurrency limit.

Reject unknown dependencies, duplicate IDs, self-dependencies, and cycles. Never invent or rewrite the canonical task status vocabulary.

### Agent Runtime

Input: task envelope, resolved route, workspace path, allowed tools/commands, timeout, and cancellation signal.

Output: structured lifecycle events, process exit status, changed paths, logs/artifact references, and a worker report.

The first adapter is Claude Code. Keep the adapter boundary provider-neutral so another CLI can be added later without changing the scheduler.

### Workspace Manager

Input: repository, base branch/revision, task ID, and declared owner files.

Output: task worktree path, branch name, base commit SHA, and workspace status.

Use one worktree per implementation task. Never reuse the operator's primary checkout for parallel writes. Do not remove a workspace with uncommitted changes; preserve failed workspaces for inspection.

## Source-of-truth rules

- Engineering OS owns task status, dependencies, acceptance criteria, and evidence state.
- AI Coding Hub/runtime owns execution attempts and resolved provider/model metadata.
- Workspace Manager owns only workspace lifecycle and Git metadata.
- Agent Runtime reports events; it cannot independently mark a task complete.
- Existing `core/contracts/task-contract.md`, `core/contracts/evidence-contract.md`, and `registry/task-state-machine.json` remain canonical.
- No duplicate Jira-like task database or dashboard is introduced here.

## Safety defaults

- One task per worker and one isolated worktree per implementation task.
- Maximum three concurrent workers initially.
- One retry by default; retries are new execution attempts.
- No overlapping write scopes in the same scheduling batch.
- Workers cannot push, open PRs, merge, release, deploy, or access production by default.
- Preserve the base SHA, branch, changed paths, commands, exit codes, and test evidence.
- Keep secrets out of task prompts, workspace files, logs, and artifacts.
- Human approval is required before branch publication or PR creation.

## Repository boundary

This repository is the reusable distribution source. It contains these contracts, schemas, fixtures, and validation. The running modules belong in the separate AI Coding Hub/runtime repository described by [the remote hub architecture](remote-ai-hub-architecture.md). Do not put runtime services, database records, credentials, or worker images in this template repository.
