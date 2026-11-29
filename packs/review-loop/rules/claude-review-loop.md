<!-- review-loop:start -->
## Review loop

After a non-trivial edit on a ticket, run `ticket-reviewer`, fix findings at confidence 75 or above, then run `ticket-test-runner`. Copy the verifier's exit codes into `tickets/<id>.evidence.json` before the status becomes `review`.

The builder does not set `done`. The session sets `done` only after the Opus advisor has seen that evidence file and the required commands exited 0.

The Stop hook is a reminder. It does not mark a ticket done.
<!-- review-loop:end -->
