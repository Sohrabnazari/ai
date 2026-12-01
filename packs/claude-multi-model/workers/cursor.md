# Cursor Agent worker profile

Use this profile only when the orchestrator has selected the Cursor CLI adapter and the task has an isolated Git worktree.

## Implementation mode
- Use the interactive Cursor Agent CLI in the assigned worktree; preserve its normal permission prompts.
- Work only inside the task's declared file ownership and follow the approved specification.
- Do not use `--force`, `--yolo`, API keys, custom endpoints, or unattended write mode.
- Do not broaden scope or edit files owned by another worker.
- Run relevant tests and report exact commands and exit codes.
- Do not push, create pull requests, merge, deploy, or change provider configuration.

## Review mode
- Use Cursor Ask mode (`--mode ask`) for read-only review.
- Inspect the assigned diff and relevant surrounding code without editing files.
- Report actionable findings with severity, file/line, failure scenario, evidence, and suggested correction.

## Model selection
- Use only exact model IDs returned by the authenticated Cursor CLI's model listing.
- The display labels "Neon High" and "Carbon High" are aliases only; do not select them until the account exposes matching model IDs and the high-effort setting is confirmed.

## Required handoff
Return changed paths, summary, tests and exit codes, unresolved risks, and worktree status to Claude for integration and final review.
