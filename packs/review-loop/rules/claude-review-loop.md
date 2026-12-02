<!-- review-loop:start -->
## Review loop

Before implement, write the completion contract on the ticket: each acceptance criterion and the evidence that proves it. After a non-trivial edit on a ticket, run `ticket-reviewer`. Fix findings at confidence 75 or above, run the verifier, and review again. Stop after three rounds that still have such a finding, write `Escalation: review did not converge` on the ticket, and ask a person. For a high-risk ticket, or one that touches authentication, sessions, money, personal data, or dependencies, also run `ticket-security-auditor`. Then run `ticket-test-runner`. Copy the verifier's exit codes into `tickets/<id>.evidence.json` before the status becomes `review`.

The builder does not set `done`. The session sets `done` only after the Opus advisor has seen that evidence file and the required commands exited 0.

The Stop hook is a reminder, and it runs `.claude/hooks/scope-guard.py`, which warns about changed files outside `owner_files`. It does not mark a ticket done.

Rules for one part of the project can live in `.claude/rules/<topic>.md` with `paths:` frontmatter. Claude loads them only when it works on matching files, which keeps `CLAUDE.md` short.
<!-- review-loop:end -->
