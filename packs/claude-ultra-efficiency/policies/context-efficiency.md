# Context and cache efficiency policy

## Preserve useful reuse

Cache reads are not inherently waste. Keep stable instruction prefixes stable and reuse verified context where it remains current.

## Reduce avoidable work

- Do not load the whole repository when a task-specific file map is available.
- Reuse verified exploration results only when their commit/revision still matches the task base.
- Retrieve architecture, ADRs, and code references by task scope.
- Do not repeat the same search in parent and child agents without a reason.
- Do not send full transcripts, full diffs, or unrelated project documents to every worker.
- Keep volatile task details out of stable instruction prefixes.
- Record context package references, source revisions, omissions, and estimated token budgets.

## Session handoff

A handoff must contain task ID and objective, current branch and base SHA, completed work and evidence, changed files and ownership scope, failed attempts and unresolved questions, and the next exact action.

Do not carry unrelated conversation history into the next task.

## Desktop storage and session continuity

- Use `/storage` only as a local cleanup workflow. Preview worktree age, disk use, and dirty state before removal.
- Uncommitted changes are lost with a removed worktree; require commit/backup or explicit discard approval.
- Preserve sessions, conversations, and branches when removing local worktrees.
- Preserve idle-compaction and model-switch summaries as concise handoff context; do not carry unrelated transcript history.
- Restore queued local-session messages with stable IDs and idempotent acknowledgement to prevent duplicate execution.

## Measurement

Report fresh input, output, cache creation, and cache reads separately. Track duplicate exploration, repeated tool calls, compaction, task success, rework, and human intervention.

Do not optimize for the lowest cache-read count. Optimize for fewer tokens and less latency per verified successful task without quality regression.
