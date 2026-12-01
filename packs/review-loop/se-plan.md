# Software engineering plan

Fill the command fields in `tickets/PROJECT.md` from this checkout before starting tickets. Tick each step by linking the ticket ids that carried it.

- [ ] 1. Requirements. Write the outcome and the constraints from this repo's docs and the current code.
- [ ] 2. Explore. The read-only explorer names the files.
- [ ] 3. Plan. Break the work into tickets with acceptance criteria, size, priority, category, dependencies, and `owner_files`. The advisor reviews the plan before implement.
- [ ] 4. Implement. The Opus advisor accepts the plan first. Then one Haiku `ticket-worker` per unblocked ticket, each in its own worktree, only that ticket's `owner_files`. Overlapping file lists wait. Write a failing test first when the repo already has a test runner.
- [ ] 5. Verify. Run lint, typecheck, test, and build using the commands in `tickets/PROJECT.md`.
- [ ] 6. Review. A read-only reviewer inspects the diff. The parent fixes items at confidence 75 or above.
- [ ] 7. Evidence. Write `tickets/<id>.evidence.json` from the verifier's exit codes and the commit.
- [ ] 8. Document. Update the docs this behavior makes wrong, or record that behavior did not change.
- [ ] 9. Pull request. Commit on the ticket branch and open the pull request. The advisor sees the evidence before `done`.
- [ ] 10. Human review. A person reviews and merges. Name the risk tier on the ticket in step 1, and keep Prohibited work away from agents. The agent does not merge or deploy.

## Model routing

Send each role to the cheapest model that can do it. Escalate on a failed check, not on a hunch.

| Role | Claude |
| --- | --- |
| Explore, review, verify, ticket worker | haiku |
| Lead session that plans, integrates, and fixes | sonnet |
| Advisor, before `implement` and before `done` | opus |

Escalate by having the lead session do the work, with the advisor reviewing it, when the risk is high, the verifier fails twice in a row, or the reviewer and verifier disagree. Write the reason on the ticket. If more than a fifth of tickets escalate, revisit this table.

A ticket cannot move from `implement` to `done`. The path is evidence, then review, then the advisor, then human review, then `done`.

Two tickets run together only when their `owner_files` lists do not overlap.

Progress is size-weighted, from the status weights on `tickets/BOARD.md`:

`sum(size × weight) / sum(size)`.
