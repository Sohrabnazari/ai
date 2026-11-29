---
type: se-plan
project: Sohrabnzr-Website
---

# Software engineering plan

One Next.js app. Commands come from the root `package.json` on branch `develop`. The skill package in this website repo is separate from this plan.

- [x] 1. Requirements. `pnpm` scripts are `dev`, `lint`, `build`, and `start`. There is no `test` script.
- [ ] 2. Explore `src/` for the ticket before editing.
- [ ] 3. Plan. One ticket owns each set of files.
- [ ] 4. Implement on a worktree or a branch from `develop`.
- [ ] 5. Verify with `pnpm run lint`, `pnpm exec tsc --noEmit`, and `pnpm build`. Skip test until a `test` script exists.
- [ ] 6. Review.
- [ ] 7. Evidence. `test` stays `not_run` while the script is missing. `done` still requires lint, typecheck, and build to exit 0.
- [ ] 8. Document.
- [ ] 9. Pull request with `gh pr create` when `origin` is `github.com`.

## Tickets

- [WEB-001](tasks/WEB-001.md) treat lint, tsc, and build as the required checks
