# Project profiles

`frontend` is the template to apply. It combines the four project snapshots below into one Next.js and Nx setup. `copy-into.sh` uses it when you pass no profile name.

```bash
./copy-into.sh /absolute/path/to/the/frontend
```

The other folders are the settings collected from each checkout. The portal worktrees share a few files, so those files are stored once and `core-banking-portal/worktrees.md` says which checkout uses which file. Pass a folder name to install that snapshot instead of `frontend`.

No project defines its own `.claude/agents/`. The parallel-ticket agents stay in the template root.

What the installer copies from a profile:

- `PROJECT.md` becomes `tickets/PROJECT.md` when that file is missing or still the blank template
- `claude.settings.json` merges the Nx plugin and sandbox into `.claude/settings.json` when the checkout has `nx.json`
- `CLAUDE.frontend.md` is added to `CLAUDE.md` when the profile has one
- `ai.config.json` is copied only when the checkout does not already have one
- `mcp.json` is copied to `.mcp.json` only when the checkout does not already have one

`claude.settings.local.json` is kept here as a record. The installer does not copy it. It allows `sudo` package installs and one internal URL from a single session.

| Profile | Agent config on disk | Source |
| --- | --- | --- |
| `frontend` | Combined `ai.config.json`, `.mcp.json`, command rules, Next.js and antislop notes | The four snapshots below |
| `core-banking-portal` | `ai.config.json`, seven `.mcp.json` variants, Claude settings on two branches, one local permission file | `Code/core-banking-portal/` |
| `core-banking/upgrade-nx-to-23` | `ai.config.json`, `.mcp.json` with no `nx-mcp` and no Storybook server | `Code/core-banking/chore/upgrade-nx-to-23` |
| `core-banking/update-next-to-16` | No `ai.config.json`, no `.mcp.json`, no `.claude/settings.json` | `Code/core-banking/chore/update-next-to-16` |
| `sepandar-front` | No agent config files. Commands only | `Code/sepandar-front` |
| `Sohrabnzr-Website` | `AGENTS.md` only: Next.js generated rules, plus the antislop skills | `Code/Sohrabnzr-Website` |
