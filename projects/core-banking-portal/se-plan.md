---
type: se-plan
project: core-banking-portal
---

# Software engineering plan

Checkout: `Brain/Code/core-banking-portal/develop`.


- Test: `npm test` (`nx run-many -t test`)
- Lint: `npm run lint`
- Typecheck: `npm run type-check`
- Build: `npm run build` (`nx build`)
- Package manager: npm. `packageManager` is unset.
- Apps: `deposit-portal`, `loc-portal`


A linked worktree is already the ticket checkout. Do not create a second worktree inside it.

- [x] 1. Requirements. The repo is an Nx workspace with `deposit-portal` and `loc-portal`.
- [ ] 2. Explore. Per ticket, with the read-only explorer.
- [ ] 3. Plan. Tickets below are the worktrees already on disk. Lock `owner_files` before implement.
- [ ] 4. Implement. One worktree per ticket.
- [ ] 5. Verify. `npm test`, `npm run lint`, `npm run type-check`, `npm run build`.
- [ ] 6. Review.
- [ ] 7. Evidence. No ticket is `done` until `tickets/<id>.evidence.json` exists in that checkout.
- [ ] 8. Document.
- [ ] 9. Pull request. `develop/package.json` does not name the git host. Fill `tickets/PROJECT.md` from `git remote get-url origin` in the checkout.

## Tickets

- [PORTAL-001](tasks/PORTAL-001.md) deposit signature selection
- [PORTAL-002](tasks/PORTAL-002.md) deposit product search
- [PORTAL-003](tasks/PORTAL-003.md) mask env secrets in logs
