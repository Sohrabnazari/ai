# Task contract

A task is a bounded, independently verifiable unit of work.

## Required task fields

- `id`: stable unique identifier.
- `title`: concise outcome.
- `status`: value from the project's task board vocabulary.
- `priority` and `size`: project-defined values.
- `acceptance_criteria`: observable conditions for completion.
- `owner_files`: exact files/directories the implementation may change.
- `depends_on` / `blocked_by`: explicit task relationships.
- `evidence`: path to verification evidence when applicable.

## Ownership and parallelism

- Implementation stays inside `owner_files`.
- A task that needs additional files must pause, update its plan/ownership, and obtain approval before editing them.
- Two tasks may run concurrently only when their owner file sets do not overlap and they do not share generated outputs, migrations, or other conflicting side effects.
- A folder owns every path inside it, so a folder and a file in that folder overlap.
- A checkout that is already a linked worktree opens the agent in that directory. A normal clone uses one worktree per task.
- A task must not overwrite uncommitted user changes or another task's work.

## Completion

The builder does not set `done`. Completion requires acceptance criteria evidence, required verification results, review, and advisor approval as defined by the active pack.
