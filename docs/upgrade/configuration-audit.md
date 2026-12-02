# ANSE-UPGRADE-001 configuration audit

Snapshot date: 2026-12-02. Findings from the inventory and from this repository. Nothing was changed.

## Findings

| # | Finding | Evidence | Suggested action |
| --- | --- | --- | --- |
| 1 | Three Codex installs at two versions | Standalone 0.169.0 is first on `PATH`. The two nvm copies are 0.167.0 | Keep one install, then upgrade it |
| 2 | OpenCode is a single install reached by symlink | The user-bin entry points at the OpenCode directory binary, version 2.4.1 | No cleanup needed. Never run 1.x and 2.x against the same configuration, because the first 2.x launch converts the shared database |
| 3 | `agent` is ambiguous | The Cursor build is found first, the Grok build second | Call `cursor-agent` explicitly. The H0 inventory collector already does |
| 4 | Two pnpm installs | 12.23.0 on `PATH`, 12.18.0 as a global npm package | Remove the global npm copy |
| 5 | Node.js line (resolved) | v26.13.1 is the nvm default and v24.22.2 is also installed. v26 entered LTS in October 2026 ([releases](https://nodejs.org/en/about/releases/)). Of the projects checked, only `sepandar-front` pins a line: `.nvmrc` v24.7.0 and `engines.node` `>=24.0.0`, which v26 satisfies | Decided 2026-12-02: stay on v26 and take the 26.14.0 patch. Keep v24.22.2 until `sepandar-front` passes its tests on v26. Change no project's `engines` field in this plan. Whether the other applications run on Node 26 is not verified, so validation step 22 runs before the new patch becomes the default |
| 6 | `advisorModel` policy (resolved) | `advisorModel` is a supported Claude Code setting that `/advisor` saves in user settings ([advisor docs](https://code.claude.com/docs/en/advisor)). The repository wrongly called it non-native and the pack validator rejected it | Decided 2026-12-02: it stays a user-level preference. Packs and the installer do not write it, and the validator and docs now say so |
| 7 | Default model policy (resolved, not a conflict) | The user default is `haiku` in the user settings file. The pack writes `opus` into a project's own settings when installed. `tests/packs/validate.py` only checks the pack files, never the user settings. Project settings override user settings ([settings docs](https://code.claude.com/docs/en/settings)). How the `model` key itself resolves across scopes was not confirmed in the docs | Decided 2026-12-02: keep `haiku` as the user default for ad hoc sessions. Installed projects run an Opus lead with Haiku workers. To override one installed project, use its `.claude/settings.local.json`. Confirm once with `/model` in an installed project |
| 8 | Skills live in two places | `.agents/skills` holds many skills and `.claude/skills` holds a smaller set | Inventory both, remove duplicates, and keep shared procedures in `.agents/skills` |
| 9 | Command hooks are installed by the legacy installer only | The safe settings projector only allows static echo `Stop` hooks, so the destructive-command and post-edit hooks come from `providers/claude/settings/hooks.fragment.json` | Keep this split, and document it when the safe installer starts managing settings |
| 10 | No MCP 2026-07-28 coverage | No repository document or test mentions it | Add a compatibility test per server before enabling Tasks or elicitation |
| 11 | Roadmap states lag behind merges | `registry/platform-roadmap.json` still records many merged milestones as draft or in progress. The progress board derives status from merged pull requests | Update the recorded states or generate them |
| 12 | Sensitive files exist in agent homes | Credential and auth files are present under the Claude and Codex directories. Their contents were not read | Keep them out of any shared or published copy of these configurations |

## Not audited

Contents of MCP configuration, hooks, permission rules, Codex `config.toml`, OpenCode `opencode.jsonc` and Cursor rules. A content audit needs a redaction step first.
