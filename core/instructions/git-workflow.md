# Git workflow

## Before editing

- Inspect \`git status\`, the current branch, remotes, and the repository's contribution instructions.
- Preserve pre-existing user changes. Do not reset, stash, clean, or overwrite them without approval.
- Work on the requested branch or an isolated task branch/worktree according to repository policy.
- Confirm the base branch from the repository's configured default branch; do not assume \`main\`.

## During implementation

- Keep each task within its declared \`owner_files\`.
- Parallel tasks are safe only when their owned file sets do not overlap and they do not share conflicting generated outputs.
- Do not amend or rewrite commits that are not owned by the current task.
- Keep commits focused and messages descriptive when commits are requested.
- Follow the target repository's branch and commit conventions. When no project-specific policy exists, use the shared [branch and commit convention guide](../../docs/git-branch-and-commit-conventions.md).

## Before completion

- Review \`git diff\` and \`git status\`; inspect staged and unstaged changes.
- Run the relevant verification commands and record their real exit codes.
- Do not commit, push, publish an image, deploy, or open an externally visible change unless the task or user explicitly authorizes it.
- Never force-push or discard user work.
- Summarize branch, changed files, checks, and any remaining blockers.
