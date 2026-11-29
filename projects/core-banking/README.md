# core-banking

`Code/core-banking/` is two more checkouts of the same remote as core-banking-portal: `https://vcs.sadad.co.ir/scm/dep-pro/core-banking-portal.git`.

## upgrade-nx-to-23

Has `ai.config.json`, `ai.config.example.json`, and `mcp.json`.

`ai.config.json` matches `core-banking-portal/ai.config.no-storybook.json`: agent mode `review`, skills and MCP on, quality checks off, applications `deposit-portal` and `loc-portal`.

`mcp.json` matches `core-banking-portal/mcp/no-nx.json`: no `nx-mcp`, docs path `./docs`, no Storybook server.

Commands in `PROJECT.md` come from this checkout's `package.json`.

## update-next-to-16

No `ai.config.json`, no `.mcp.json`, no `CLAUDE.md`, no `AGENTS.md`, and no `.claude/settings.json`.

`PROJECT.md` records the commands from this checkout. They differ from `upgrade-nx-to-23`: tests are `nx test`, lint includes eslint, and typecheck runs `tsc` for deposit-portal and loc-portal only.
