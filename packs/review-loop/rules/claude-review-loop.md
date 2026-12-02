<!-- review-loop:start -->
## Review loop

The main Claude session runs Opus and owns planning, scheduling, integration, evidence review, and PR publication. All subagents are forced to Haiku. One `ticket-worker` runs per approved task in its own worktree.

After implementation, run `ticket-test-runner` against the exact worktree and expected commit SHA, then run `ticket-reviewer` read-only against that same task diff. Fix actionable findings at confidence 75 or above. Copy actual verifier exit codes and commit identity into `tickets/<id>.evidence.json`.

Workers commit locally but do not push, create PRs, merge, or mark tasks done. Opus publishes a task PR only after verification and review. The human owner approves protected merges.

The Stop hook is a reminder. It does not mark a ticket done.
<!-- review-loop:end -->
