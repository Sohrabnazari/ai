# ANSE-UPGRADE-001 environment inventory

Snapshot date: 2026-12-02, updated the same day after the first upgrade run (see the run log in the [upgrade plan](upgrade-plan.md)). One Ubuntu development machine, collected read-only.

How it was collected: `python3 tools/h0_inventory.py` for the host, system and provider CLI facts, plus `--version` on each executable found on `PATH`, `npm ls -g --depth=0`, `type -a`, and a listing of configuration file names. No credentials, environment dump, hostname or file contents were read. MCP server health (`claude mcp list`, `opencode mcp list`) and `claude doctor` were not run, because they can start servers or write state.

This is a dated snapshot, not proof of runtime behavior. Authentication, permissions, hooks and MCP connectivity are not verified here.

## Host

| Item | Value |
| --- | --- |
| OS | Ubuntu 26.04.1 LTS, kernel 7.0.0-44-generic, x86_64 |
| CPU and memory | 12 logical CPUs, about 32 GB RAM |
| Root disk | about 46 GB free of 250 GB (ext4) |
| Container runtime | Docker CLI 29.10.1 (daemon not queried) |
| Git | 2.53.0, no global `core.hooksPath` |

## Runtimes and package managers

| Tool | Installed | Notes |
| --- | --- | --- |
| Node.js | v26.13.1 active | v24.22.2 is also installed under nvm |
| npm | 12.2.3 | Upgraded from 12.2.2 |
| pnpm | 12.25.1 | One install: the standalone one. The duplicate global npm copies were removed |
| Corepack | 0.36.0 | |

## Agent CLIs

| CLI | Installed | Where |
| --- | --- | --- |
| Claude Code | 2.1.331 | Standalone install in the user bin directory. An update to 2.1.334 failed twice on a network timeout and left an empty 2.1.334 placeholder file |
| Codex CLI | 0.169.0 | Standalone install only. The npm copies under both nvm Node lines were removed. Older standalone release 0.160.0 is kept on disk. An update to 0.173.0 timed out and was skipped |
| OpenCode | 2.4.3 | One binary in the OpenCode directory, reached through a symlink from the user bin directory. Upgraded from 2.4.1 |
| Cursor Agent | 2026.12.02-5c6ebdc | Reached as `cursor-agent` and as `agent`. Upgraded from 2026.11.05-86047df |
| Grok Build | 1.0.97 | Also installs an `agent` executable |
| Gemini CLI | not installed | |
| Herdr | app 0.1.18, `hc` CLI 0.1.23 | Installed on 2026-12-02 with the project's installer into the user bin directory. `herdr-app` opens the app and `hc --skill` prints the agent-facing skill |
| T3 Code CLI | v0.1.9 | `t3` is a launcher script written by the desktop app. It runs the CLI bundled inside the app under `/opt`, so its version is the desktop app's version. The user bin entry is a symlink to that launcher |
| T3 Code desktop app | v0.1.9 (the bundled CLI reports it) | Installed under `/opt` as "T3 Code (Beta)" with a `t3code` launcher in `/usr/bin` and an autostart entry. `dpkg` does not own the files. A separate runtime directory under the T3 data directory holds downloaded versions 0.1.7 (recorded as active) and 0.1.13 (about 490 MB, unused) |

## `PATH` ambiguity

`agent` resolves to two executables: the Cursor build in the user bin directory comes first, and the Grok build second. Today the first match is Cursor. A change in `PATH` order silently switches it to Grok, so scripts must call `cursor-agent` or an absolute path.

## Other global npm packages

`autocannon`, `ccusage`, `cf`, `mcp-docs-service`, `npkill`, `npm-check-updates`, `npm`, `pnpm`, `@openai/codex`.

## Configuration present

Names only. Contents were not read, except the top-level key names of the Claude settings file.

| Location | Present |
| --- | --- |
| Claude | settings, local settings, instructions file, plans, skills (including a synced skills folder), plugin store, MCP discovery state |
| Codex | config, instructions file, memories, model cache, vendored skills cache |
| OpenCode | `opencode.jsonc`, service file, package manifest |
| Cursor | `mcp.json`, CLI config, many saved plans |
| Shared skills | `.agents/skills` holds many skills and `.claude/skills` holds a smaller set |

Claude user settings: default model `haiku`, `advisorModel` `opus`, one `Stop` hook, no `enabledPlugins` entries.

## Not collected

- MCP server list and connectivity for Claude Code, OpenCode, Codex and Cursor.
- `claude doctor` output.
- Latest versions of Cursor Agent, Grok Build, Docker, Git and npm.
- The T3 Code desktop app version, and which OpenCode version the app expects.
- Application dependencies (Next.js, Nx) for any project.
