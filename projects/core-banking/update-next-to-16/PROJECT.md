# Project commands

Filled from `core-banking/chore/update-next-to-16/package.json`. This checkout has no `ai.config.json`, `.mcp.json`, or `.claude` settings.

- Default branch: develop
- Test command: npm test
- Lint command: npm run lint
- Typecheck command: node node_modules/@typescript/native/bin/tsc --noEmit -p apps/deposit-portal/tsconfig.json && node node_modules/@typescript/native/bin/tsc --noEmit -p apps/loc-portal/tsconfig.json
- Pull-request host: bitbucket (https://vcs.sadad.co.ir/scm/dep-pro/core-banking-portal.git)
- Pull-request command:
- Notes: `npm test` runs `nx test`. This checkout is already a worktree on branch `chore/update-next-to-16`. Open Claude in this directory. Open the pull request on vcs.sadad.co.ir.
