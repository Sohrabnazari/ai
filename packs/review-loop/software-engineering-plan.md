# Software engineering plan

Fill the command fields in `tickets/PROJECT.md` from this checkout before starting tickets. Tick each step by linking the ticket ids that carried it.

- [ ] 1. Requirements. Write the outcome and the constraints from this repo's docs and the current code.
- [ ] 2. Explore. The read-only explorer names the files.
- [ ] 3. Plan. Break the work into tickets with acceptance criteria, size, priority, category, dependencies, and `owner_files`. Write the [completion contract](#completion-contract) on each ticket. The advisor reviews the plan and the contract before implement.
- [ ] 4. Implement. The Opus advisor accepts the plan first. Then one Haiku `ticket-worker` per unblocked ticket, each in its own worktree, only that ticket's `owner_files`. Overlapping file lists wait. Write a failing test first when the repo already has a test runner.
- [ ] 5. Verify. Run lint, typecheck, test, and build using the commands in `tickets/PROJECT.md`.
- [ ] 6. Review. Follow [review by a second model](#review-by-a-second-model). For a high-risk ticket, or one that touches authentication, sessions, money, personal data, or dependencies, a read-only security auditor also reviews. Run the scope guard: it reports changed files outside `owner_files`.
- [ ] 7. Evidence. Write `tickets/<id>.evidence.json` from the verifier's exit codes and the commit. Every row of the completion contract points at its evidence.
- [ ] 8. Document. Update the docs this behavior makes wrong, or record that behavior did not change.
- [ ] 9. Pull request. Commit on the ticket branch and open the pull request. The advisor sees the evidence before `done`.
- [ ] 10. Human review. A person reviews and merges. Name the risk tier on the ticket in step 1, and keep Prohibited work away from agents. The agent does not merge or deploy.

## Completion contract

Before any code, the ticket says what "done" means and what proves it. Write one row per acceptance criterion:

| Acceptance criterion | Evidence that proves it |
| --- | --- |
| The new status chip shows in the search list | Unit test "shows the status chip", exit 0 |
| Nothing else changed | Lint, typecheck, and test commands from `tickets/PROJECT.md`, all exit 0 |
| A user sees the chip | Browser check of the page, no new console errors |

Evidence is a test name with its exit code, a command with its exit code, a browser check with its console result, or a diff. "Looks fine" is not evidence.

- The advisor reads the contract with the plan, before `implement`.
- A criterion without evidence keeps the ticket out of `review`.
- When a criterion changes during the work, change the contract first and say why on the ticket.

## Review by a second model

The model that wrote a change never approves it. With Claude only, the repeated rounds run on Haiku and the advisor runs once on Opus.

| Who wrote the change | First review, repeated | Final review, once |
| --- | --- | --- |
| `ticket-worker` (Haiku) | `ticket-reviewer` (Haiku), a fresh sub-agent with its own context | Opus advisor |
| The lead session (Sonnet), after an escalation | `ticket-reviewer` (Haiku) | Opus advisor |

1. The reviewer reads the diff against the completion contract and reports findings with a confidence.
2. The lead session fixes every finding at 75 or above, then the verifier runs again.
3. The reviewer reads the new diff. Repeat until no finding is at 75 or above.
4. Stop after three rounds that still have such a finding. Write `Escalation: review did not converge` on the ticket and ask a person.
5. The advisor reads the diff, the contract, and the evidence file once. It does not edit. Its findings go back to step 2.

Reviewers and the advisor are read-only. Other tools follow the same loop with a fresh read-only pass as the reviewer.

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
