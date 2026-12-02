# Repository audit

Verified against https://github.com/Sohrabnazari/ai on 2026-12-01 with `gh`, on `main`.

| Item | Result |
| --- | --- |
| Default branch | `main` |
| What `main` is | A copy-in kit: `core/`, `providers/`, `packs/frontend`, `packs/review-loop`, `skills/` |
| Branches | 183. None named `feat/agentic-dev-*` |
| Open pull requests | 112, all left as drafts or open. This audit did not merge any |
| T3, cmux, or tmux pack on `main` | Absent before this pack |
| Account-aware routing on `main` | Role names exist in `core/contracts/agent-contract.md`. They assume Claude, Cursor, and Grok ids. They do not probe the machine |
| Unmerged phase branches | Present, including orchestration evaluations and account-discovery experiments. They are not on `main` and this pack does not vendor them |

`main` already isolates writers with worktrees (`packs/frontend/worktrees.md`) and already opens GitHub pull requests from `tickets/PROJECT.md`. This pack adds the T3 lead, the capability probe, and the rule that a missing provider is skipped.

Phases 01 through 08 in the request are one pack. Splitting them into eight branches would leave `copy-into.sh` half-wired and would repeat the unmerged phase branches.
