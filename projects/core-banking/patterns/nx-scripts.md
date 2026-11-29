---
type: pattern
project: core-banking
---

# Nx scripts on the upgrade worktree

`chore/upgrade-nx-to-23/package.json` runs the suite through npm scripts: `npm test`, `npm run lint`, `npm run type-check`, and `npm run build`. `update-next-to-16` exposes the same four names. Use those scripts instead of calling Nx binaries by hand.
