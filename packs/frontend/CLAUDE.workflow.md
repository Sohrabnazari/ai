<!-- parallel-dev:start -->
## Standard development workflow

Follow this for every ticket under `tickets/`. The board is `tickets/BOARD.md`. Commands, the default branch, and the pull-request host are in `tickets/PROJECT.md`.

Status moves in order: `backlog` → `explore` → `plan` → `implement` → `test` → `review` → `document` → `pr` → `done`.

1. **Explore.** Delegate to the `ticket-explorer` sub-agent. Record the files, call sites, and constraints on the ticket. Leave code unchanged.
2. **Plan.** Write the approach and the acceptance criteria on the ticket. Consult the Opus advisor before moving the status to `implement`. Lock the `owner_files` list in the same step.
3. **Implement.** After the Opus advisor accepts the plan, launch one `ticket-worker` per unblocked ticket in the same turn. Each worker is Haiku and uses its own worktree. It edits only that ticket's `owner_files`. Tickets whose file lists overlap wait. Write a failing test first when the repo already has a test runner, then make it pass.
4. **Test.** Delegate to the `ticket-test-runner` sub-agent. It runs in this checkout. Fix failures here. Consult the Opus advisor when the same failure remains after two fixes.
5. **Review.** Delegate to the `ticket-reviewer` sub-agent. Fix the issues it reports above the confidence bar in its instructions.
6. **Document.** Update the docs or comments that this behavior change makes wrong. Skip this step when behavior is unchanged, and say so on the ticket.
7. **PR.** Commit on the ticket branch with a message that names the ticket id. Push and open a pull request using the host in `tickets/PROJECT.md`. Consult the Opus advisor before marking the ticket `done`.

Parallel rule: two tickets may be in progress together only when their `owner_files` lists do not overlap. A file that appears on two tickets stays on one ticket; the other ticket waits.

The orchestrator session plans and updates the board. Each implementation session owns one ticket, one worktree, and one pull request. Haiku sub-agents get a short brief: the ticket id, the file paths, the question, and the shape of the answer.
<!-- parallel-dev:end -->
