<!-- review-loop:start -->
## Review loop

The main Claude session runs Opus and owns planning, scheduling, integration, evidence review, and PR publication. All subagents are forced to Haiku. One `ticket-worker` runs per approved task in its own worktree. Before implement, write the completion contract on the ticket: each acceptance criterion and the evidence that proves it.

After implementation, run `ticket-test-runner` against the exact worktree and expected commit SHA, then run `ticket-reviewer` read-only against that same task diff. Fix actionable findings at confidence 75 or above, run the test-runner, and review again. Stop after three rounds that still have such a finding, write `Escalation: review did not converge` on the ticket, and ask a person. For a high-risk ticket, or one that touches authentication, sessions, money, personal data, or dependencies, also run `ticket-security-auditor`. Copy actual verifier exit codes and commit identity into `tickets/<id>.evidence.json`.

Workers commit locally but do not push, create PRs, merge, or mark tasks done. Opus publishes a task PR only after verification and review. The human owner approves protected merges.

The Stop hook is a reminder. It does not mark a ticket done.
The Stop hook runs `.claude/hooks/scope-guard.py`, which warns about changed files outside `owner_files`. It does not mark a ticket done.

Rules for one part of the project can live in `.claude/rules/<topic>.md` with `paths:` frontmatter. Claude loads them only when it works on matching files, which keeps `CLAUDE.md` short.
<!-- review-loop:end -->
