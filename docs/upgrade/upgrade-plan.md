# ANSE-UPGRADE-001 upgrade plan

Status: proposed. Nothing here has been run. Every command below was checked against the installed CLI's own help output on 2026-12-02, but not executed.

Inputs: [environment inventory](environment-inventory.md), [compatibility matrix](compatibility-matrix.md), [configuration audit](configuration-audit.md). Recovery steps are in the [rollback plan](rollback-plan.md) and acceptance tests in the [validation checklist](upgrade-validation.md).

## Rules

1. Take the backup in the rollback plan first. No step starts without it.
2. Upgrade one component at a time and run its validation before the next.
3. Stop at the first failed validation. Do not continue to the next component.
4. Run the upgrades from a terminal outside the agent being upgraded.
5. Do not touch application dependencies (Next.js, Nx). They are a separate decision.
6. Close every running Claude Code, Codex, OpenCode and Cursor session before its upgrade.

## Decisions needed before step 1

| Decision | Options | Why it blocks |
| --- | --- | --- |
| `advisorModel` policy | Decided 2026-12-02: user-level setting, not written by packs or the installer | Resolved, see audit finding 6 |
| Default model | Decided 2026-12-02: keep `haiku` as the user default, and let installed projects use the pack's `opus` lead | Resolved, see audit finding 7 |
| Node.js line | Decided 2026-12-02: stay on v26 and take the 26.14.0 patch | Resolved, see audit finding 5 |
| Is T3 Code used? | Decided 2026-12-02: yes. CLI v0.1.9 and the desktop app are installed | Resolved. No official OpenCode minimum was found, so validation step 18 checks it on the machine |

## Step 1: remove duplicates

Goal: one install of each tool, so a version check means what it says.

| Duplicate | Keep | Remove |
| --- | --- | --- |
| Codex npm copies (0.167.0) under the Node 26 and Node 24 nvm lines | The standalone install that `codex` resolves to | Run `npm uninstall -g @openai/codex` once under each nvm Node line |
| pnpm global npm copy (12.18.0) | The standalone `pnpm` that resolves first | Run `npm uninstall -g pnpm` |

Check after each removal: `type -a codex` and `type -a pnpm` list one entry, and `codex --version` and `pnpm --version` still print.

Do not remove anything else in this step. The `agent` ambiguity is fixed by naming `cursor-agent` explicitly in scripts, not by deleting a file.

## Step 2: upgrade the agent CLIs

Order: T3 Code, Cursor Agent, Codex, OpenCode, Claude Code. T3 Code goes first so that its provider support is current before OpenCode changes. The last one is the tool most of your work depends on, so it goes last, after the procedure is proven.

| CLI | Check first | Upgrade | Target | Then |
| --- | --- | --- | --- | --- |
| T3 Code | `t3 --version`, then open the app | The desktop app's sidebar Update button | v0.1.13 | `t3 --version` reports 0.1.13, and the app still connects to OpenCode. Do not rely on `t3 update`, see the note below |
| Cursor Agent | `cursor-agent update --help` for the channel list | `cursor-agent update` | newest build on the default channel | `cursor-agent --version` |
| Codex CLI | `codex update --help` | `codex update` | 0.173.0 | `codex --version`, then `codex doctor` |
| OpenCode | `opencode upgrade --help` | `opencode upgrade 2.4.3` | 2.4.3 | `opencode --version` |
| Claude Code | `claude update --help` | `claude update` | 2.1.334 | `claude --version`, then `claude doctor` |
| Grok Build | `~/.grok/bin/agent update --help` | `~/.grok/bin/agent update --check` first, then `update` | newest | `~/.grok/bin/agent --version` |

Notes:
- T3 Code: on this machine `t3` is a launcher that runs the CLI bundled in the desktop app, so update the desktop app with its sidebar Update button. `t3 update 0.1.13` was tried on 2026-12-02: it downloaded 0.1.13 into the T3 data directory but left the recorded active version at 0.1.7 and `t3 --version` at 0.1.9. OpenCode as a provider updates under Settings, Providers. Update OpenCode from the command line as below, and do not run two OpenCode versions against the same data.
- OpenCode stays on the 2.x line. Do not run `opencode-ai`, which is the 1.x package. A 1.x process against the same data would not match the 2.x database.
- Read the changelog for 2.1.332 through 2.1.334 before upgrading Claude Code, and for Codex releases 0.170 through 0.173 before upgrading Codex.
- Use the full path for the Grok build, because plain `agent` currently resolves to Cursor.

After each upgrade run the matching checks in the validation checklist.

## Step 3: upgrade runtimes (only after the decisions above)

| Tool | Command | Condition |
| --- | --- | --- |
| pnpm | `pnpm self-update 12.25.1` | The workspace's `packageManager` field still accepts it |
| Node.js | `nvm install 26.14.0` | Decided. Run validation step 22 on one project with 26.14.0 before changing `nvm alias default`. Keep v24.22.2 installed until `sepandar-front` passes its tests on v26 |

Keep v24.22.2 installed until every project is confirmed on the chosen line.

### Other global npm packages

After step 1, update the packages that are not duplicates of a standalone install:

    npm -g install ccusage@20.1.2 npm@12.2.3

Hold two of them back: `npkill` 1.0.0 is a major release, so read its notes first, and `cf` 1.0.0-rc.7 is a release candidate. Do not use the single combined command that `ncu` prints, because it would also reinstall the Codex and pnpm npm copies that step 1 removes. Run this under the Node line that is the default (v26).

## Step 4: MCP compatibility

Do not enable MCP Tasks, elicitation or other 2026-07-28 features in this step. First collect evidence.

1. For each agent, list the configured servers from its configuration file. Do not run `claude mcp list` or `opencode mcp list` as an inventory step, because they connect to servers and can start local processes. Run them only when you accept that.
2. For each server record: transport, package and version, and the protocol revision it negotiates.
3. Compare against the 2026-07-28 changelog, noting the removed handshake and session header, and the deprecated Roots, Sampling and Logging.
4. Add one compatibility test per server to the repository, then decide per server whether to upgrade.

## Step 5: shared skills

1. Inventory `.agents/skills` and `.claude/skills` with their descriptions.
2. List duplicates and conflicting rules, and keep one copy of each.
3. Move provider-independent procedures to `.agents/skills`, and keep provider-specific ones in their own directory.
4. Check discovery and invocation in each agent.

## Out of scope

Replacing the model default, installing Gemini CLI, application dependency upgrades, and any change to MCP server versions.
