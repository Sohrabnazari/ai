# Project profiles

Settings collected from the checkouts under `Code/`. Each folder is one project. The portal worktrees share a few files, so those files are stored once and `core-banking-portal/worktrees.md` says which checkout uses which file.

No project defines its own `.claude/agents/`. The parallel-ticket agents stay in the template root.

Install a profile with the shared workflow:

```bash
./copy-into.sh /absolute/path/to/the/checkout core-banking-portal
```

The profile name is the folder under `projects/`. `core-banking` has two checkouts, so pass `core-banking/upgrade-nx-to-23` or `core-banking/update-next-to-16`.

What the installer copies from a profile:

- `PROJECT.md` becomes `tickets/PROJECT.md` when that file is missing or still the blank template
- `claude.settings.json` merges `extraKnownMarketplaces`, `enabledPlugins`, and `sandbox` into `.claude/settings.json`
- `ai.config.json` is copied only when the checkout does not already have one
- `mcp.json` is copied to `.mcp.json` only when the checkout does not already have one

`claude.settings.local.json` is kept here as a record. The installer does not copy it. It allows `sudo` package installs and one internal URL from a single session.

| Profile | Agent config on disk | Source |
| --- | --- | --- |
| `core-banking-portal` | `ai.config.json`, seven `.mcp.json` variants, Claude settings on two branches, one local permission file | `Code/core-banking-portal/` |
| `core-banking/upgrade-nx-to-23` | `ai.config.json`, `.mcp.json` with no `nx-mcp` and no Storybook server | `Code/core-banking/chore/upgrade-nx-to-23` |
| `core-banking/update-next-to-16` | No `ai.config.json`, no `.mcp.json`, no `.claude/settings.json` | `Code/core-banking/chore/update-next-to-16` |
| `sepandar-front` | No agent config files. Commands only | `Code/sepandar-front` |
| `Sohrabnzr-Website` | `AGENTS.md` only: Next.js generated rules, plus the antislop skills | `Code/Sohrabnzr-Website` |
