---
name: loop-harness
description: Run long engineering tasks as a loop of short fresh-context iterations, one verified task per iteration, with state kept in files and git instead of the model's context. Use for large multi-feature work, unattended or scheduled runs, and when a single long session starts summarizing or skipping work.
---

# Loop Harness

Use this skill when a task is too large for one session: many features, many hours, or work that must be verified step by step. It defines how to plan the work as a task file and how each iteration behaves. It reuses existing contracts (`packs/review-loop`, task packets, provider execution); it does not add a task database, orchestrator or evaluation system. Background: `docs/agent-harness-engineering.md`.

## When not to use

- Small or exploratory tasks that fit one session.
- Work without runnable verification (no tests, checks or acceptance commands). Define acceptance first or ask the owner.

## Setup (once, with human approval)

1. Write `loop/requirements.md` from the approved request: goals, non-goals, constraints.
2. Break it into `loop/tasks.json` per `references/loop-contract.md`. Each task is small enough for one iteration and has checkable acceptance commands.
3. Write `loop/config.json`: iteration, time and cost budgets, allowed commands, verification commands, stop conditions, attempt limit.
4. Get explicit owner approval of scope, budget and allowed commands before the first iteration. Work on a branch, never main.

## One iteration

1. Start from a fresh session. Read project instructions, `tasks.json` and `progress.md` only. Ignore anything not in files or git.
2. Pick exactly one task: the first `todo` whose dependencies are `done`. Set it `in_progress`.
3. Implement inside its `owned_files`. Reuse existing code and conventions.
4. Run the task's acceptance commands and the project's verification commands.
5. All pass: set `done`, store commands and exit codes as `evidence`. Any fail: increment `attempts`, record the failure, set `todo`, or `blocked` once the attempt limit is reached.
6. Commit with the task id in the message. Append what changed, learned and failed to `progress.md`.
7. Exit. Do not start the next task in the same session.

## Guardrails

- Completion is decided by verification output, never by your own summary or belief.
- Edit only `status`, `attempts` and `evidence` in `tasks.json`. Never change acceptance criteria, `config.json` or `requirements.md`; propose changes to the owner instead.
- No pushes to the default branch, destructive commands, secret access or dependency/infrastructure changes unless the task and config allow them.
- Stop and report when: all tasks are `done`; a budget is reached; a task hits its attempt limit; a verification command is unavailable; or changes appear outside `owned_files`.
- Mark unavailable tools and unverified results as such, never as passed.
- High-risk tasks get an independent reviewer pass (`review-loop`) before `done`.

## Stop report

Tasks done, blocked and todo, evidence per done task, budget used and left, failures and their causes, decisions needed from the owner.
