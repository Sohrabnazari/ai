# Implementation workflow

## Goal

Deliver the smallest complete change that meets the approved task.

## Steps

1. Read the task, approved plan, acceptance criteria, and applicable project instructions.
2. Confirm branch/worktree and cleanly identify pre-existing changes.
3. Re-check the task's `owner_files`; do not edit outside them without updating the plan and obtaining approval.
4. Inspect implementation patterns, callers, tests, and public contracts.
5. Implement incrementally. Prefer existing abstractions and dependencies.
6. Add or update tests and documentation required by the behavior change.
7. Run focused checks while working.
8. Inspect the complete diff for unrelated edits, generated artifacts, secrets, and compatibility issues.
9. Report files changed, design decisions, checks, and remaining risks.

Stop and ask before expanding scope, changing a public contract, changing a database schema, or changing production deployment configuration.
