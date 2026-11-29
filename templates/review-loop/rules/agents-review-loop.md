<!-- review-loop-agents:start -->
## Review loop

Read `tickets/SE-PLAN.md` and the ticket before editing. After a non-trivial edit, call the reviewer, apply findings at confidence 75 or above, call the verifier, and write `tickets/<id>.evidence.json`.

A ticket moves to `done` only when that evidence file exists, the required commands exited 0, and the advisor has seen the file. Code changes stay in this checkout.
<!-- review-loop-agents:end -->
