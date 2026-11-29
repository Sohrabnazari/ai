---
type: se-plan
project: sepandar-front
---

# Software engineering plan

Single checkout at `Brain/Code/sepandar-front`. A new ticket uses `claude --worktree <branch>` from that clone unless the checkout is already a linked worktree.

- [x] 1. Requirements. Nx apps listed in the project index. Root scripts supply test, lint, type-check, and build.
- [ ] 2. Explore the app a ticket names before editing.
- [ ] 3. Plan one ticket per app change. `owner_files` must not overlap.
- [ ] 4. Implement.
- [ ] 5. Verify with `npm test`, `npm run lint`, `npm run type-check`, and `npm run build`.
- [ ] 6. Review.
- [ ] 7. Evidence.
- [ ] 8. Document.
- [ ] 9. Pull request. Fill the host from `git remote get-url origin`.

## Tickets

- [SEP-001](tasks/SEP-001.md) record the app list and the four commands on the first real ticket
