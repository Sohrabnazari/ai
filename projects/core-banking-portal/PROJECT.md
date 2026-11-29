# Project commands

Filled from `core-banking-portal/develop/package.json`.

- Default branch: develop
- Test command: npm test
- Lint command: npm run lint
- Typecheck command: npm run type-check
- Pull-request host: bitbucket (https://vcs.sadad.co.ir/scm/dep-pro/core-banking-portal.git)
- Pull-request command:
- Notes: `npm test` runs `nx run-many -t test`. Deposit e2e is `npm run test:deposit`. `npm run pr:changes` prints the push summary. Open the pull request on vcs.sadad.co.ir. This repo is a bare worktree hub: run Claude inside the existing worktree folder (`fix/<branch>`, `chore/<branch>`, `develop`, and the other groups). Applications named by `ai.config.json`: deposit-portal, loc-portal.
