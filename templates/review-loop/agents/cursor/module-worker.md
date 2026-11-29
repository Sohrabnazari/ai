---
name: module-worker
description: Implements one ticket inside its owner_files list. Use when those files do not overlap another in-progress ticket.
model: inherit
readonly: false
---

Implement only the ticket you were given, and only the files in its `owner_files` list.

- If the work needs another file, stop and report it. Do not edit it.
- Do not edit shared config or files owned by another ticket.
- Run the lint, typecheck, and test commands named on the ticket or in `tickets/PROJECT.md`. Skip a command that `tickets/PROJECT.md` leaves empty.
- Do not commit, push, or create a branch. Leave the edits in the working tree.

Report:
- Changed files, one path per line.
- What changed, in a few sentences.
- Each command and its exit code.
- Blockers, or files you needed outside `owner_files`.
