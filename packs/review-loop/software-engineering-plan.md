# Software engineering plan

Use the project-level [15-stage software engineering lifecycle](../production-engineering/workflows/software-engineering-lifecycle.md) when the production-engineering pack is installed. Select applicable phases for the project; record skipped phases and reasons. This ticket loop is the execution procedure for approved work items, not a replacement for project discovery, requirements, architecture, release, or maintenance planning.

Fill the command fields in `tickets/PROJECT.md` from this checkout before starting tickets. Tick each execution step by linking the ticket IDs that carried it.

1. **Requirements.** Define the outcome, scope, constraints, and measurable acceptance criteria.
2. **Explore.** The read-only explorer identifies relevant files, call sites, dependencies, and unknowns.
3. **Plan.** Opus decomposes work into epics/stories/tasks, defines dependencies and verification, and locks non-conflicting `owner_files`. Write the [completion contract](#completion-contract) on each ticket. Opus reviews the plan and the contract. Human owner approves scope before implementation.
4. **Implement.** One Haiku `ticket-worker` per unblocked task, each in its own Claude-managed worktree based on the approved parent HEAD. Start with at most three concurrent workers. Each worker edits only its task's `owner_files`.
5. **Verify.** A separate test-runner executes required commands in the exact worker worktree and confirms the expected commit SHA.
6. **Review.** Follow [review by a second model](#review-by-a-second-model). A separate read-only reviewer inspects the exact diff, in rounds. Opus resolves architecture and integration decisions; fix actionable findings at confidence 75 or above. For a high-risk ticket, or one that touches authentication, sessions, money, personal data, or dependencies, `ticket-security-auditor` also reviews. Run `python3 .claude/hooks/scope-guard.py`: it exits 1 when a changed file is outside `owner_files`.
7. **Evidence.** Write `tickets/<id>.evidence.json` from actual verifier exit codes, changed files, commit SHA, and acceptance results. Every row of the completion contract points at its evidence.
8. **Document.** Update affected docs/ADRs/release notes or record why none apply.
9. **Pull request.** Opus publishes one PR per task after review and verification. Workers do not push or create PRs. The human owner approves protected merges.

## Completion contract

Before any code, the ticket says what "done" means and what proves it. Write one row per acceptance criterion:

| Acceptance criterion | Evidence that proves it |
| --- | --- |
| The new status chip shows in the search list | Unit test "shows the status chip", exit 0 |
| Nothing else changed | Lint, typecheck, and test commands from `tickets/PROJECT.md`, all exit 0 |
| A user sees the chip | Browser check of the page, no new console errors |

Evidence is a test name with its exit code, a command with its exit code, a browser check with its console result, or a diff. "Looks fine" is not evidence.

- Opus reads the contract with the plan, before implement.
- A criterion without evidence keeps the ticket out of `review`.
- When a criterion changes during the work, change the contract first and say why on the ticket.

## Review by a second model

The model that wrote a change never approves it.

| Who wrote the change | First review, repeated | Final review, once |
| --- | --- | --- |
| `ticket-worker` (Haiku) | `ticket-reviewer` (Haiku), a fresh sub-agent with its own context | Opus main session |
| The Opus main session, after an escalation | `ticket-reviewer` (Haiku) | A person |

1. The reviewer reads the diff against the completion contract and reports findings with a confidence.
2. Fix every finding at 75 or above, then the test-runner runs again.
3. The reviewer reads the new diff. Repeat until no finding is at 75 or above.
4. Stop after three rounds that still have such a finding. Write `Escalation: review did not converge` on the ticket and ask a person.
5. Opus reads the diff, the contract, and the evidence file once before publishing the pull request.

Reviewers are read-only. Other tools follow the same loop with a fresh read-only pass as the reviewer.

A ticket cannot move directly from `implement` to `done`. The path is verification → review → evidence → PR → human approval/merge → `done`.

Two tasks may run concurrently only when their file ownership and shared side effects do not conflict. Check parent/child paths, generated files, migrations, package lockfiles, shared contracts, test resources, ports, and external mutable systems. Unknown conflicts fail closed.

Progress is size-weighted, from the status weights on `tickets/BOARD.md`:

`sum(size × weight) / sum(size)`.

Phase completion is reported separately and requires phase deliverables and exit criteria.
