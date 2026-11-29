# Projects

Plans for checkouts that already exist under `Brain/Code`. The code stays in those checkouts. These notes record the engineering steps and the tickets taken from each repo's scripts and app names. They are not a copy of the source.

| Project | Checkout | Commands recorded from |
| --- | --- | --- |
| core-banking-portal | `Brain/Code/core-banking-portal/develop` | `develop/package.json` |
| core-banking | `Brain/Code/core-banking/chore/upgrade-nx-to-23` | that worktree's `package.json` |
| sepandar-front | `Brain/Code/sepandar-front` | root `package.json` |
| Sohrabnzr-Website | `Brain/Code/Sohrabnzr-Website` | root `package.json` |

`copy-into.sh` is not run by these notes. Run it on a checkout when you want the agents planted there.

Progress for a project is `sum(size × weight) / sum(size)` using the weights on `templates/review-loop/tickets/BOARD.md`.

```dataview
TABLE status, category, size, priority
WHERE type = "task"
SORT project, id
```
