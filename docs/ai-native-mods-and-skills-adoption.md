# AI-native setup: skills, plugins and Claude Code mods

An implementation-ready brief for an AI agent. It records what was checked, what this kit already covers, what to adopt, and what to build. Companion to [skills-and-plugins-catalog.md](skills-and-plugins-catalog.md). Machine-readable data: `packs/agent-skills-catalog/catalog.json`.

Checked on 2026-12-03 from each aitmpl.com page and ponytail's INSTALL.md. Source code, `plugin.json` and hook files were not read. Network and telemetry behavior is "not shown" on every page unless stated. The scanner scores on the pages are partial, automated static analysis, not proof.

## What a mod is

A mod is a Claude Code function-hook package, installed with `npx claude-code-templates@latest --mod <category>/<name>` into `.claude/skills/<name>/`. It loads as `<name>@skills-dir` in a trusted project (Claude Code 2.1.287 or later; some need newer). Options live under `pluginConfigs["<name>@skills-dir"].options` in `~/.claude/settings.json`. Mods are Claude Code only. Codex, Cursor, Gemini and Grok cannot load them, so for those agents the mod ideas become kit-owned rules, hooks and registry data.

All installs use unpinned `@latest`, which the scanner flags as a rug-pull risk. Treat every mod as unreviewed code until its source is read and pinned.

## Findings

| Mod | What it does | Overlaps in this kit | Decision |
|---|---|---|---|
| `observability/universal-audit-log` | One JSONL line per hook dispatch, 2 MiB cap, `.claude/logs/mods-audit.jsonl`. | Audit and operations-metrics milestones; `docs/hook-debugging.md` | Evaluate. Check whether prompts are logged in plaintext. |
| `security/human-gate` | Asks before deploy, publish, push to protected branches, money, outbound posts, destructive SQL. Refuses held calls in `claude -p`. | `block-destructive.sh`, autonomy policy, approval contracts (U1, E4 to E7) | Evaluate as a second layer. Heuristic only, Bash tool only. |
| `ui/turn-inspector` | Per-turn input, output, real token totals, context bar. Memory only. | `docs/hook-debugging.md`, cost routing evidence | Evaluate. Shows file contents on screen. |
| `ui/agent-flow` | Subagent tree with prompts, tool calls, answers. | Worktree-per-ticket workers, multi-agent evaluation | Evaluate. Disk behavior not shown. |
| `ui/stack-viewer` | Maps loaded skills, hooks, MCP servers and settings precedence. | Installer status, hook registration, ownership rules | Evaluate. Reads settings files and masks secrets. |
| `productivity/jev-model-router` | Routes model and effort per prompt via a third-party classifier. | `cost-aware-model-routing.md`, routing policy | Skip. Sends prompts out when a key is set; main-model switching breaks the prompt cache. Build the policy in the kit instead. |
| `productivity/jev-skill-suggestion` | Hides the skill listing, attaches one skill per prompt. | `model-skill-routing-*` docs | Skip. Hides skills, edits settings, sends prompts out. |
| `productivity/ultra-config` | Five settings profiles that rewrite global permissions, env and effort. | `claude-ultra-efficiency` pack and profiles | Skip. Persistent global rewrites. Profile ideas belong in the pack. |
| `productivity/aitmpl` | In-session catalog browser; install button runs unpinned npx. | This catalog | Skip. |
| `ui/live-preview` | Headless screenshots of any URL saved into the project. | Frontend workflow | Skip for now. Revisit for frontend projects. |
| `games/pet` | Virtual pet. | None | Skip. |
| `observability/prompt-cache-control` | Unknown. The page could not be fetched. | `claude-ultra-efficiency` | Unverified. Read its source before deciding. |

Nothing was installed on this PC. The five "evaluate" mods are read-only observers or a gate and are the only candidates.

## Plugins and marketplaces (second pass)

Pages read only; no repository source or LICENSE was opened except where a page shows one.

| Item | Source | Facts | Decision |
|---|---|---|---|
| `ponytail` | DietrichGebert/ponytail | Two Node lifecycle hooks (events not named; hooks.json returned 404). Ruleset injected into every subagent by default. Writes `~/.claude/.ponytail-active`, `~/.config/ponytail/config.json`, a statusline script, optional `statusLine` setting. Other agents: `codex plugin add ponytail@ponytail`, `gemini extensions install github.com/DietrichGebert/ponytail`. Cost log and webhook: not shown. | Conflicts (subagent injection, settings writes). Opt-in. |
| `champion-kit` | claude-plugins-official, Apache-2.0 | No hooks, no MCP. Seven adoption skills, one read-only agent. | Skip. Not an engineering tool. |
| `subagents-pane` | qaokss/claude-agents-view, MIT | Snapshots to `~/.claude/mods-data/` about once a second, greps transcripts, reads Codex and Gemini logs. No network claimed. | Skip. |
| `ratchet` | krishansubudhi/ratchet, Apache-2.0 | Line-count budget that only decreases. Stop hook blocks over-budget turns; PostToolUse warns. Writes `.ratchet.json` in the repo. Setup fetches remote instructions. | Evaluate. Matches the quality-gate direction; read `scripts/` for the uvx pin. |
| `secret-redactor` (mod) | davila7/claude-code-templates, MIT | One `tool.call` hook redacts credential-shaped text in tool results; withholds output if redaction fails. Regex only. | Evaluate. Strongest match for playbook item 2. |
| Other mods from the 51-entry catalog | aitmpl catalog JSON | `protected-paths-guard`, `large-edit-confirmation`, `policy-ceiling`, `admin-capability-lockdown` are relevant to autonomy policy. Pages not read. | Evaluate after reading. |
| `claude-plugins-official` | Anthropic, 255 plugins | Pick single plugins. `commit-commands`, `hookify`, `security-guidance`, `claude-md-management` touch commits, hooks and CLAUDE.md. | Evaluate per plugin. |
| `ccplugins`, `agentsys`, `claude-forge`, `claude-review-loop`, `gmickel` | various | Worktree, commit, PR, CLAUDE.md and hook behavior collides with this kit's rules. `2-commit-fast` removes co-author footers. | Conflicts. |
| `claude-hud`, `playwright-skill`, `knowledge-work-plugins`, `alirezarezvani-claude-skills`, `claude-code-plugins-plus-skills`, `claude-workflow-v2`, `plugins-for-claude-natives`, `claude-notifications-go`, `hashicorp/agent-skills`, `Airtable/skills`, aitmpl hub | various | Overlap, large footprint, third-party webhooks, or domain-specific. `playwright-skill` duplicates `webapp-testing`. | Skip. |

Licenses were not shown for most marketplaces. Treat them as unknown.

## Third pass: Stitch and prompt-cache-control

- `stitch-design`, `stitch-build`, `stitch-utilities` (Google Stitch skills, Apache-2.0, pinned to a commit): skip. `upload-to-stitch` tells the agent to read MCP config files for an API key and uploads file contents; the other two overlap the frontend workflow. Only the DESIGN.md idea is relevant and design-first templates already cover it.
- `prompt-cache-control` (MIT): evaluate the idea only. It reads settings files and `~/.claude.json` and can compact on its own when idle. A cache-aware note belongs in `claude-ultra-efficiency`.

## Implemented from this review

PR 221 adds `protect-paths.sh` and `secret-scan.sh`, taking the useful parts of `protected-paths-guard` and `secret-redactor` without installing either. Remaining backlog items (audit-log schema, stack report, size ratchet, headless-refusal case) are not started.

## Languages and agents

Mods and plugins are Claude Code only. For Codex, Cursor, Gemini and Grok the usable output is: text-only skills via `npx skills add -a <agent>`, and kit-owned hooks, policies and registry data. ponytail and agentsys advertise multi-agent installs; none were tested here.

## Build backlog update

Add to items 1 to 6: (7) secrets-redaction hook for tool output, ported from the secret-redactor idea and tested with `hook_selftest.py`; (8) protected-paths rule (`.env`, lockfiles, CI files) added to `block-destructive.sh`; (9) a repo-size ratchet as an optional quality gate, evaluated against ratchet.

## What to build in this kit (from the findings)

Each item is offline, tool-agnostic where possible, and independent.

1. **Hook audit log contract.** A JSONL schema (event, hook, duration, decision, no prompt text by default) and a self-test, extending `tools/hook_selftest.py`. Gives Codex, Cursor, Gemini and Grok the same evidence the mod gives Claude.
2. **Approval categories policy.** Extend `autonomy-policy` (milestone U1) with human-gate's categories: deploy, publish, push-protected, money, outbound, data. Reuse them in `block-destructive.sh` rather than installing a second gate.
3. **Headless refusal rule.** Held actions are refused, not auto-approved, when no one can be asked (`claude -p`). Add a case to the hook self-test.
4. **Stack report tool.** `tools/stack_report.py` that lists loaded skills, hooks, packs and provider files per agent with precedence, redacting secret-looking values. Mirrors stack-viewer for all five providers.
5. **Pin-or-read rule.** The catalog planner already prints a warning on unpinned mod installs. Add a validator that refuses a default-install entry that is a mod or has hooks (done in this change).
6. **Routing stays kit-owned.** Keep model and skill routing in registry policy files with evaluation evidence. Do not adopt third-party classifiers that receive prompts.

## Install plan for an agent

1. Run `python3 .ai/vendor/packs/agent-skills-catalog/tools/skills_catalog.py plan --agent <agent>`. Only `frontend-design` and `mcp-builder` appear by default.
2. For any mod, run `plan --include <id>`, read the mod's source on GitHub (`davila7/claude-code-templates`, `cli-tool/components/mods/`), pin a version, install in a scratch project, and run `claude plugin validate` on the folder to list every hook and `$` call.
3. Install per-user only after the user names the mod. Never install two gates or two audit logs.

## Risks to carry forward

- Unpinned `npx ...@latest` executes remote code.
- Mods that log or display prompts hold sensitive content; do not use them in regulated repos without a data-handling decision.
- Mods that edit `~/.claude/settings.json` change security settings the kit's rules say need explicit approval.
- Fail-open hooks (audit log, model router, skill suggestion) do not enforce anything; only human-gate fails closed.

## Status

Catalog and planner support for mods: done in this change. Items 1 to 4 above: not started.
