Work only on ticket TICKET-000 in this checkout.

Read that ticket, `tickets/PROJECT.md`, and the Standard development workflow in `CLAUDE.md`. Move the ticket status as each step finishes. Update the board row to match.

Use `ticket-explorer` while exploring, `ticket-test-runner` to run tests, and `ticket-reviewer` before the pull request. Consult the Opus advisor before leaving `plan`, when the same test failure remains after two fixes, and before marking the ticket `done`.

Stay inside the ticket's `owner_files`. When the work needs another file, stop and add it to the ticket as a question instead of editing it.

Commit on the ticket branch. Open the pull request with the command in `tickets/PROJECT.md`. When that command is blank, write the title and body on the ticket and stop.
