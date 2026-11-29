---
type: pattern
project: core-banking-portal
---

# One worktree per ticket

The portal keeps each fix or chore in its own linked worktree under `Brain/Code/core-banking-portal/<group>/<name>/`. Open the agent in that directory. `claude --worktree` is for a normal clone, not for a checkout that is already a linked worktree.

Checks from `develop/package.json`: `npm test`, `npm run lint`, `npm run type-check`, `npm run build`.
