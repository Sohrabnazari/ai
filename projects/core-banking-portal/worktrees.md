# Worktree settings map

Each row is one checkout under `core-banking-portal/`. The files live in this profile folder. `.cursor/mcp.json` matches `.mcp.json` in the same checkout, so it is not listed again.

Live `ai.config.json` files keep quality checks off. The `.example` files are the checks-on versions.

| Checkout | ai.config | mcp | Claude settings |
| --- | --- | --- | --- |
| `chore/ai-tooling` | `ai.config.json` | `mcp/nx-timeout-storybook.json` |  |
| `chore/build-and-ts-config` | `ai.config.json` | `mcp/nx-timeout-storybook.json` |  |
| `chore/ci-jenkins-portal-pipeline` | `ai.config.json` | `mcp/nx-timeout-storybook.json` |  |
| `chore/deps-safe-bumps` | `ai.config.json` | `mcp/nx-timeout-storybook.json` |  |
| `chore/docker-build-cache` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `chore/env-test-urls` | `ai.config.json` | `mcp/nx-storybook.json` |  |
| `chore/nx-ts-jest-config` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `chore/protect-protected-branches` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `chore/upgrade-nx-to-23` | `ai.config.json` | `mcp/nx-timeout-storybook.json` | claude.settings.json |
| `chore/upgrade-nx-to-24.0.5` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `chore/upgrade-versions` | `ai.config.no-storybook.json` | `mcp/nx-timeout.json` |  |
| `chore/version-updates-merge-comparison` | `ai.config.no-storybook.json` | `mcp/no-nx.json` | claude.settings.json |
| `develop` | `ai.config.json` | `mcp/develop.json` |  |
| `e2e/deposit-opening-test` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `e2e/deposit-portal-e2e-product-conversion` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `e2e/test-documentation-pages` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `e2e/update-test-recorder` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `feat/demo` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `feat/docs-portal` | `ai.config.json` | `mcp/develop.json` |  |
| `fix/client-expired-sso-redirect` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `fix/deposit-customer-edit-mode` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `fix/deposit-opening-confirm-and-signatures` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `fix/deposit-opening-edit-mode` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `fix/deposit-product-search` | `ai.config.json` | `mcp/no-nx-storybook.json` |  |
| `fix/deposit-signature-selection` | `ai.config.no-storybook.json` | `mcp/common.json` | claude.settings.local.json |
| `fix/external-withdrawal-batch-sign` | `ai.config.json` | `mcp/develop.json` |  |
| `fix/jenkins-local-remote-deploy` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `fix/lint-and-type-gates` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `fix/mask-env-secrets-in-logs` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `fix/nodejs-4.0.2` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `fix/opening-finance-deposit-number` | `ai.config.json` | `mcp/nx-timeout-storybook.json` |  |
| `fix/owner-relationship-enum` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `fix/theme-color-tokens` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `hotfix/user-info-test-utils` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `refactor/cartable-state-and-response-types` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `refactor/deposit-widget-renames` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `refactor/es-target-esnext` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `refactor/opening-beneficiaries-follow-up` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `refactor/opening-external-signers-only` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `refactor/shared-e2e-helpers` | `ai.config.json` | `mcp/nx-storybook.json` |  |
| `refactor/shared-widget-components` | `ai.config.json` | `mcp/no-nx-storybook.json` |  |
| `refactor/vigilant-cartwright` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
| `release/0.0.30-demo` | `ai.config.no-storybook.json` | `mcp/common.json` |  |
