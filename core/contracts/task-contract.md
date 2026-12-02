# Task contract

A task is a bounded, independently verifiable unit of work. The Engineering OS owns the canonical task lifecycle; project-local ticket boards may use adapter-specific labels.

## Required task fields

- id: stable unique identifier.
- project_id: owning project.
- title and requested_outcome: concise, observable outcome.
- status: canonical Engineering OS state from the task-state-machine registry.
- priority and optional size: project-defined planning values.
- base_revision: immutable Git base SHA before work starts.
- acceptance_criteria: stable IDs and observable completion conditions.
- owner_files: exact files/directories the implementation may change.
- depends_on: explicit task dependencies; graph must be acyclic.
- execution_policy: autonomy mode, write mode, allowlisted commands/providers, budget and timeout.
- evidence_refs: links/paths to verifier-produced evidence when applicable.

The JSON contract is schemas/engineering-task.schema.json. State transition events use schemas/task-transition.schema.json.

## Canonical lifecycle

queued → preparing → exploring → awaiting_plan_approval → implementing → verifying → awaiting_review → awaiting_action_approval → completed

Tasks may become blocked, failed, or cancelled where permitted by the state machine. Terminal states cannot transition again. A retry creates a new immutable run attempt.

## Ownership and parallelism

- Implementation stays inside owner_files.
- A scoped_write task must declare one or more owner files.
- A read_only task must not claim writable source files.
- A task that needs additional files must pause, update its plan/ownership, and obtain approval before editing them.
- Two tasks may run concurrently only when their owner file sets do not overlap and they do not share generated outputs, migrations, or other conflicting side effects.
- A folder owns every path inside it, so a folder and a file in that folder overlap.
- A checkout that is already a linked worktree opens the agent in that directory. A normal clone uses one worktree per task.
- A task must not overwrite uncommitted user changes or another task's work.

## Approval and completion

- Plan approval is required before implementation starts.
- Review and verification use independent read-only contexts by default.
- Push, PR publication, merge, release, deploy, destructive operations, write-scope expansion and budget expansion require approval bound to the exact action payload.
- Evidence records actual commands, exit codes, changed files and acceptance-criterion results.
- Missing required checks are not_run, never a pass.
- The builder does not set completed. Completion requires acceptance evidence, required verification results, review and configured approval.

## Project-local board compatibility

Existing ticket boards may retain labels such as backlog, todo, plan, implement, test, review, document, pr, and done. An adapter maps those labels to the canonical Engineering OS lifecycle. There must be one authoritative task state, not a competing state machine per provider.
