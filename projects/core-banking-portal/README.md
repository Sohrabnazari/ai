# core-banking-portal

Source: `Code/core-banking-portal/`. Default branch `develop`. Remote `https://vcs.sadad.co.ir/scm/dep-pro/core-banking-portal.git`. Open pull requests on that host. `npm run pr:changes` prints the change summary. `gh` does not apply.

43 checkouts have `ai.config.json`. They use two live configs and seven MCP configs. The map is `worktrees.md`.

## ai.config.json

Every live file has the agent enabled in `review` mode, skills and MCP on, and quality checks off (`runLint`, `runTests`, `runBuild`, `runTypeCheck`, `checkScripts` are false). `testFailure` is `warn` with 0 attempts. `allowAutoFix` is false. Applications are `deposit-portal` and `loc-portal`.

| File | Where it matches | Difference |
| --- | --- | --- |
| `ai.config.json` | `develop` and the other rows in `worktrees.md` that name this file | MCP list includes `core-banking-storybook` |
| `ai.config.no-storybook.json` | The rows that name this file | Same checks, no Storybook MCP entry |
| `ai.config.example.json` | `develop`'s `ai.config.json.example` | Checks on, `reviewWithAgent` true, `testFailure` auto with 1 attempt, Storybook included |
| `ai.config.no-storybook.example.json` | The example beside the no-Storybook live file | Checks on, no Storybook MCP entry |

## MCP

`.cursor/mcp.json` in a checkout is the same bytes as that checkout's `.mcp.json`. `mcp.json` in this folder is the `develop` file, which is what `copy-into.sh` installs when a checkout has none.

| File | Servers that differ from the common set |
| --- | --- |
| `mcp/develop.json` | `nx-mcp` startup timeout 60s, docs path `./apps/docs-portal/content`, Storybook at `http://localhost:6006/mcp` |
| `mcp/common.json` | `nx-mcp` without a timeout, docs path `./docs`, no Storybook. This is the largest group |
| `mcp/nx-timeout-storybook.json` | `nx-mcp` timeout 60s, docs `./docs`, Storybook |
| `mcp/nx-storybook.json` | `nx-mcp` without a timeout, docs `./docs`, Storybook |
| `mcp/nx-timeout.json` | `nx-mcp` timeout 60s, docs `./docs`, no Storybook |
| `mcp/no-nx-storybook.json` | No `nx-mcp`, docs `./docs`, Storybook |
| `mcp/no-nx.json` | No `nx-mcp`, docs `./docs`, no Storybook. Same file as `core-banking/upgrade-nx-to-23/mcp.json` |

Shared servers, when present: `docs-manager`, `graphify`, `playwright`, `chrome-devtools`, `next-devtools` (`NEXT_TELEMETRY_DISABLED=1`), `antd`, `context7`, `breaking-changes`.

## Claude settings

`claude.settings.json` is on `chore/upgrade-nx-to-23` and `chore/version-updates-merge-comparison` only. It enables the `nx@nx-claude-plugins` marketplace and allows the sandbox to read and write `/tmp/.nx` and `~/.nx`.

`claude.settings.local.json` is on `fix/deposit-signature-selection` only. It allows a list of Bash commands, including `sudo apt-get`, and enables the MCP servers from the common list. The installer does not copy this file.
