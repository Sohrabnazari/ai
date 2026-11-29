---
type: se-plan
project: core-banking
---

# Software engineering plan

Two worktrees are already on disk. Each one is a ticket. Commands below are from `chore/upgrade-nx-to-23/package.json`.

- Test: `npm test` (`nx run-many -t test`)
- Lint: `npm run lint`
- Typecheck: `npm run type-check`
- Build: `npm run build`

- [x] 1. Requirements. Same portal apps, `deposit-portal` and `loc-portal`, on the upgrade worktrees.
- [ ] 2. Explore.
- [ ] 3. Plan. Tickets below.
- [ ] 4. Implement inside the named worktree.
- [ ] 5. Verify with the four commands above.
- [ ] 6. Review.
- [ ] 7. Evidence in that worktree.
- [ ] 8. Document.
- [ ] 9. Pull request after the host is read from `git remote get-url origin`.

## Tickets

- [BANK-001](tasks/BANK-001.md) upgrade Nx
- [BANK-002](tasks/BANK-002.md) update Next
