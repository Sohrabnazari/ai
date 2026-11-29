---
type: project-index
project: core-banking-portal
---

# core-banking-portal

Checkout: `Brain/Code/core-banking-portal/develop`. The hub has many linked worktrees under `fix/` and `chore/`. A ticket that already has a worktree opens the agent in that directory.


- Test: `npm test` (`nx run-many -t test`)
- Lint: `npm run lint`
- Typecheck: `npm run type-check`
- Build: `npm run build` (`nx build`)
- Package manager: npm. `packageManager` is unset.
- Apps: `deposit-portal`, `loc-portal`


- [se-plan](se-plan.md)
- Tasks in `tasks/`

```dataview
TABLE status, category, size, priority
WHERE type = "task" AND project = "core-banking-portal"
```
