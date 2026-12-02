# Agent Runtime contract

## Responsibility

Run one bounded coding-agent task and normalize its lifecycle, output, and failure information. The runtime is an adapter host, not the task scheduler.

## First adapter

Claude Code is the first supported runtime adapter. The initial profile uses Opus for the primary advisor and Haiku for every delegated task worker.

## Input

- Task ID, requested role, instructions, and acceptance criteria.
- Resolved provider/model from Agent Router.
- Workspace path and base commit.
- Allowed tools/commands and write scope.
- Timeout, retry attempt ID, and cancellation signal.

## Output

- Run ID and provider/model identity.
- Started/progress/blocked/completed/failed/cancelled events.
- Process exit code and termination reason.
- Changed file paths and commit reference when available.
- Structured worker report and artifact/log references.
- Actual verification command results; never agent-asserted pass states.

## Rules

1. Launch only a route approved by Agent Router.
2. Run inside the workspace supplied by Workspace Manager.
3. Do not create branches or worktrees directly.
4. Enforce timeout and cancellation; do not leave orphaned child processes.
5. Capture stdout/stderr and structured events without exposing secrets.
6. Preserve provider-specific capability gaps; never silently weaken permissions.
7. Return failure when output is malformed, process exits non-zero, or required evidence is missing.
8. A worker cannot update canonical task status to completed.
9. Keep the adapter interface provider-neutral; Claude Code is the first implementation, not the permanent platform boundary.

## Acceptance

- A fixture task starts and terminates with a structured result.
- Model, session, and exit information are captured.
- Timeout and cancellation are observable.
- The runtime cannot write outside the supplied workspace.
