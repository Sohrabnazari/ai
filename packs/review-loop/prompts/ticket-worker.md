Work only on ticket TICKET-000 in this checkout.

Read that ticket, `tickets/software-engineering-plan.md`, `tickets/PROJECT.md`, and the Standard development workflow in `CLAUDE.md`. Move the ticket status as each step finishes. Update the board row to match.

Use the explorer while exploring, the worker only inside `owner_files`, the reviewer before the pull request, and the verifier to run checks. Provider roles are in `providers/`.

Stay inside the ticket's `owner_files`. When the work needs another file, stop and add it to the ticket as a question instead of editing it.

Write `tickets/TICKET-000.evidence.json` from `tickets/evidence.template.json` before moving the ticket to `review`. Copy exit codes from the verifier. A sentence from the builder is not evidence.

Commit on the ticket branch. Open the pull request with the command in `tickets/PROJECT.md`. When that command is blank, write the title and body on the ticket and stop.

Do not set `done`. The session sets `done` only after the advisor has seen the evidence file and the required commands exited 0.
