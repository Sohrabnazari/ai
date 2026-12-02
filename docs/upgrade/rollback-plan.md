# ANSE-UPGRADE-001 rollback plan

Status: proposed. Nothing here has been run. Written against the install layout found on 2026-12-02.

## Backup before any change

Back up configuration, not caches or sessions: the agent directories are large (Claude about 900 MB, Codex about 3.8 GB, Cursor about 1.6 GB) and mostly hold history.

1. Close every Claude Code, Codex, OpenCode and Cursor session. OpenCode keeps its data in a SQLite database with write-ahead files, so it must be stopped before the copy.
2. Make a private backup directory:

       umask 077
       BK="$HOME/ai-env-backup-$(date +%Y%m%d-%H%M%S)"
       mkdir -p "$BK"

3. Copy these, using `cp -a` so permissions and symlinks stay:

   | Item | Path |
   | --- | --- |
   | Claude settings, instructions, skills, plugins list | `~/.claude/settings.json`, `~/.claude/settings.local.json`, `~/.claude/CLAUDE.md`, `~/.claude/skills`, `~/.claude/plugins/installed_plugins.json`, `~/.claude/plugins/known_marketplaces.json` |
   | Claude project state | `~/.claude.json` |
   | Codex configuration | `~/.codex/config.toml`, `~/.codex/AGENTS.md`, `~/.codex/memories` |
   | OpenCode configuration | `~/.config/opencode` |
   | OpenCode database | `~/.local/share/opencode/opencode.db` together with its `-wal` and `-shm` files |
   | Cursor configuration | `~/.cursor/mcp.json`, `~/.cursor/cli-config.json` |
   | Shared skills | `~/.agents/skills` |

4. The backup holds sensitive material (MCP settings and project state may contain tokens). Keep it owner-only, never commit it, never upload it. Do not back up the credential or auth files unless you want them in the backup. If you do, remember they are secrets.
5. Record the current versions in the backup directory: `claude --version`, `codex --version`, `opencode --version`, `cursor-agent --version`, `pnpm --version`, `node --version`.
6. Check the backup: list it, and confirm the OpenCode database file size matches the original.

## Version rollback per tool

The installers keep earlier builds on disk, so most rollbacks are a relink or a pinned install.

| Tool | Earlier builds on disk | Roll back to the recorded version |
| --- | --- | --- |
| Claude Code | `2.1.316`, `2.1.319`, `2.1.331` under the Claude versions directory | `claude install 2.1.331` |
| Codex CLI | standalone releases `0.160.0` and `0.169.0` | Point the `current` link of the standalone package back to the earlier release directory |
| OpenCode | not kept | `opencode upgrade 2.4.1` |
| Cursor Agent | `2026.10.14-0f9edde` and `2026.11.05-86047df` | Point the `cursor-agent` and `agent` links in the user bin directory back to the earlier version directory |
| Grok Build | not checked | `~/.grok/bin/agent update` accepts a specific version. Confirm with its help before relying on it |
| pnpm | not kept | `pnpm self-update 12.23.0` |
| Node.js | `v24.22.2` and `v26.13.1` kept under nvm | `nvm use 26.13.1`, and `nvm alias default 26.13.1` if the default changed |

The Codex and Cursor relinks were read from the directory layout, not tested. Test them on a spare copy before depending on them.

## Configuration rollback

- Restore single files from the backup with `cp -a`. Restore one tool at a time, with that tool closed.
- OpenCode: stop OpenCode, restore the database file with its `-wal` and `-shm` files from the same backup, then start the version recorded in the backup. Mixing a database from one backup with write-ahead files from another corrupts it.
- If a hook breaks sessions, remove that one entry from the settings file rather than restoring everything.

## When to roll back

| Signal | Action |
| --- | --- |
| Tool does not start, or reports a configuration error | Roll back that tool's version, then compare its settings with the backup |
| Validation checklist item fails and is not fixed within one attempt | Roll back that tool and stop the plan |
| OpenCode data looks wrong after a version change | Stop OpenCode and restore the database set from the backup |
| An MCP server stops responding after a client upgrade | Roll back the client version first. Do not change the server in the same step |

After any rollback, run the matching checks in the [validation checklist](upgrade-validation.md) and note the result.

## Not covered

Application repositories, the contents of the credential files, and recovery from a lost backup.
