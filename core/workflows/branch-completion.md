# Branch completion workflow

## Preconditions

- Implementation is complete.
- Review findings have been addressed or explicitly accepted by the user.
- Required verification has passed.
- Evidence is recorded.
- Documentation changes are complete or explicitly not applicable.

## Steps

1. Inspect `git status` and the complete diff.
2. Confirm only task-owned files changed and no secrets or temporary artifacts are present.
3. Confirm the intended base branch and branch name.
4. Prepare a concise change summary and test report.
5. If requested and authorized, create a focused commit.
6. If requested and authorized, push and open a pull request using the repository's supported tooling.
7. Record the commit/PR references and remaining issues.
8. Mark the task done only after the advisor has reviewed the evidence and required checks have passed.

Do not push, publish, merge, deploy, or delete branches without explicit authorization. A local branch being complete does not imply a pull request was opened or merged.
