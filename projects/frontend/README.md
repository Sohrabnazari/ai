# Frontend template

One profile for a frontend app. It merges the settings collected from `core-banking-portal`, `core-banking`, `sepandar-front`, and `Sohrabnzr-Website`.

Apply it with:

```bash
./copy-into.sh /absolute/path/to/the/frontend
```

That command defaults to this profile.

## What was merged

| Piece | Taken from |
| --- | --- |
| Parallel tickets, Opus advisor, Haiku sub-agents | The template root |
| `ai.config.json` with checks on, review mode, skills, and MCP | The portal `ai.config.json.example`, which is the checks-on form of the live portal and `core-banking` configs |
| MCP servers `nx-mcp`, `docs-manager`, `playwright`, `chrome-devtools`, `next-devtools`, `antd`, `context7`, `breaking-changes`, `storybook` | Every server that appears in a portal or `core-banking` `.mcp.json`, with portable paths |
| Nx plugin and `/tmp/.nx` sandbox | `core-banking-portal/claude.settings.json`. Installed only when the target has `nx.json` |
| Command detection | `package.json` scripts from all four projects |
| Next.js docs rule and antislop | `Sohrabnzr-Website/AGENTS.md` |

`applications` is an empty list. On first use, set it from `apps/*/project.json` names, or from the single Next app name.

## Left out of the applied files

- `claude.settings.local.json`. It allows `sudo` and one internal URL from a single portal session.
- The portal-only graphify command `node ./tools/ai/run-graphify-mcp.mjs`. Add that server when the script exists.
- Docs path `./apps/docs-portal/content`. The applied docs server uses `./docs`, which is the path on the other checkouts. Point it at the app docs folder when the project uses one.
- Host-specific pull-request commands. `tickets/PROJECT.md` tells the agent to read `git remote get-url origin`.
