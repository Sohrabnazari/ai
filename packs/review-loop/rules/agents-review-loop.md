<!-- review-loop-agents:start -->
## Review loop

Read `tickets/software-engineering-plan.md` and the ticket before editing. Before implement, write the completion contract on the ticket. After a non-trivial edit, call a fresh read-only reviewer. Fix findings at confidence 75 or above, run the verifier, and review again. Stop after three rounds that still have such a finding, write `Escalation: review did not converge` on the ticket, and ask a person. Run `python3 .claude/hooks/scope-guard.py`; it exits 1 when a changed file is outside `owner_files`. Then call the verifier, and write `tickets/<id>.evidence.json`.

A ticket moves to `done` only when that evidence file exists, the required commands exited 0, and the advisor has seen the file. Code changes stay in this checkout.
<!-- review-loop-agents:end -->
