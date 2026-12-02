# ANSE-UPGRADE-001 configuration audit

Snapshot date: 2026-12-02. Findings from the inventory and from this repository. Nothing was changed.

## Findings

| # | Finding | Evidence | Suggested action |
| --- | --- | --- | --- |
| 1 | Three Codex installs at two versions | Standalone 0.169.0 is first on `PATH`. The two nvm copies are 0.167.0 | Keep one install, then upgrade it |
| 2 | OpenCode is a single install reached by symlink | The user-bin entry points at the OpenCode directory binary, version 2.4.1 | No cleanup needed. Never run 1.x and 2.x against the same configuration, because the first 2.x launch converts the shared database |
| 3 | `agent` is ambiguous | The Cursor build is found first, the Grok build second | Call `cursor-agent` explicitly. The H0 inventory collector already does |
| 4 | Two pnpm installs | 12.23.0 on `PATH`, 12.18.0 as a global npm package | Remove the global npm copy |
| 5 | Two Node.js lines installed | v26.13.1 active, v24.22.2 available | Confirm which line each project targets before changing the default |
| 6 | Policy conflict on `advisorModel` | Claude user settings set `advisorModel` to `opus`. `tests/packs/validate.py` fails any pack settings that contain `advisorModel`, with the message "remove the non-native advisorModel setting". Claude Code now offers an advisor command | Decide the policy. If `advisorModel` is supported, drop the validator rule and restore the setting in the pack, otherwise record why the user setting is kept |
| 7 | Default model differs from pack policy | User default is `haiku`. The pack validator requires the main session to default to `opus` | Decide whether the user default or the pack default wins for this machine |
| 8 | Skills live in two places | `.agents/skills` holds many skills and `.claude/skills` holds a smaller set | Inventory both, remove duplicates, and keep shared procedures in `.agents/skills` |
| 9 | Command hooks are installed by the legacy installer only | The safe settings projector only allows static echo `Stop` hooks, so the destructive-command and post-edit hooks come from `providers/claude/settings/hooks.fragment.json` | Keep this split, and document it when the safe installer starts managing settings |
| 10 | No MCP 2026-07-28 coverage | No repository document or test mentions it | Add a compatibility test per server before enabling Tasks or elicitation |
| 11 | Roadmap states lag behind merges | `registry/platform-roadmap.json` still records many merged milestones as draft or in progress. The progress board derives status from merged pull requests | Update the recorded states or generate them |
| 12 | Sensitive files exist in agent homes | Credential and auth files are present under the Claude and Codex directories. Their contents were not read | Keep them out of any shared or published copy of these configurations |

## Not audited

Contents of MCP configuration, hooks, permission rules, Codex `config.toml`, OpenCode `opencode.jsonc` and Cursor rules. A content audit needs a redaction step first.
