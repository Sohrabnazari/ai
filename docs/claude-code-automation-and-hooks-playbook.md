# Claude Code automation and hooks playbook

Status: reference and backlog. Written 2026-12-02 from a video course transcript, the official Claude Code documentation, and one vendor article. It states what is verified, what the sources got wrong, what this repository already does, and what to add. Nothing here changes behavior.

## Sources and how far to trust them

| Source | Trust | Notes |
| --- | --- | --- |
| Course transcript (scheduling, headless mode, security review, output styles, code review, Agent SDK, notifications, hooks labs) | Medium | A live walkthrough. Useful for practical findings, but several statements are guesses or out of date. |
| Official docs: [common workflows](https://code.claude.com/docs/en/common-workflows), [hooks guide](https://code.claude.com/docs/en/hooks-guide), [hooks reference](https://code.claude.com/docs/en/hooks), [scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks), [headless](https://code.claude.com/docs/en/headless), [output styles](https://code.claude.com/docs/en/output-styles), [Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | High | Read on 2026-12-02. The tail of the hooks reference was not read. |
| MindStudio article, "Claude Code hooks explained" (published 10 May 2026) | Low | No event names, no configuration, promotional content, claims without evidence. Use the idea, not the details. |

Not found in the official pages read: `/security-review` and code review. Treat everything about them below as unverified.

## What the transcript claims, checked

| Claim in the transcript | Verdict | Official statement |
| --- | --- | --- |
| `/loop` defaults to 10 minutes when no interval is given | Wrong | No fixed default. Claude picks an interval between one minute and one hour. |
| A scheduled loop expires after 3 days | Out of date | Recurring tasks expire 30 days after creation. Before Claude Code 2.1.330 the limit was 7 days. |
| Intervals under one minute are not possible | Correct | Seconds round up to the minute. |
| Reminders and loops can be listed and cancelled in plain language | Correct | Also available as the `CronCreate`, `CronList` and `CronDelete` tools. Fixed-interval loops are cancelled by asking Claude, not with Esc or Ctrl+C. |
| `claude -p` is print (headless) mode | Correct | Piped input is capped at 10 MB. Exit code 0 means success. |
| `--allowedTools` limits what a headless run may do | Correct | Takes permission-rule syntax such as `"Bash(git diff *)"`. The transcript misspelled it twice before it worked. |
| `--max-turns` and an effort flag exist | Unverified | Neither is on the headless page. Effort levels (`low`, `medium`, `high`, `xhigh`, `max`) appear in the hooks reference only. |
| Output styles are Default, Explanatory, Learning | Incomplete | Built-ins are Default, Proactive, Concise, Explanatory and Learning. Select with `/output-style <style>` (2.1.269 and later) or `/config`. |
| A custom output style moves CLAUDE.md out of the system prompt | Unverified | The docs say a custom style drops Claude Code's software-engineering instructions unless `keep-coding-instructions: true`. They do not say what happens to CLAUDE.md. |
| Changing hooks needs a restart | Not supported | The docs say edits to settings files are normally picked up by a file watcher. |
| `claude --debug` shows hook execution | Partly | It writes `~/.claude/debug/<session-id>.txt`. `/hooks` shows what is registered. `claude --debug-file <path>` and `/debug` also exist. |
| Notification hooks have types such as permission and idle prompts | Correct | See the matcher values below. |
| Code review is a cloud service billed through extra usage | Unverified | Not on any page read. |

## Verified reference

### Scheduling

- `/loop 5m check the deploy` runs a fixed interval. `/loop check the deploy` lets Claude choose. `/loop` alone runs the built-in maintenance prompt, or `loop.md` from `.claude/loop.md` or `~/.claude/loop.md` (truncated beyond 25,000 bytes).
- Units are s, m, h and d. Limits: 50 tasks per session. Tasks fire only while the session is idle, and they come back on `--resume` unless expired.
- A one-time reminder is plain language ("remind me at 3pm to push the release branch"). Claude creates a single-fire task that deletes itself.
- Build self-termination into the prompt ("do this twice, then cancel the loop"), as the transcript's lab showed. A self-paced loop ends with `ScheduleWakeup` and `stop: true`.
- `CLAUDE_CODE_DISABLE_CRON=1` turns the scheduler off. For work that must outlive a session, the docs point to cloud routines, Desktop scheduled tasks and GitHub Actions.

### Headless mode and CI

    claude -p "Review this diff for bugs" \
      --allowedTools "Read,Grep,Bash(git diff *)" \
      --output-format json

- `--output-format` is `text`, `json` or `stream-json`. JSON includes `result`, `session_id` and `total_cost_usd`, plus `structured_output` with `--json-schema`.
- From 2.1.302 a `-p` run starts in Manual mode when nothing sets a mode. `--permission-prompts none` (2.1.259 and later) denies anything that would prompt, which suits unattended runs.
- `--bare` skips hooks, skills, plugins, MCP, auto memory and CLAUDE.md discovery, and needs `ANTHROPIC_API_KEY`. **A `--bare` run therefore bypasses every hook this repository relies on.** Use it only when enforcement comes from `--allowedTools` and permission flags.
- The Agent SDK (`@anthropic-ai/claude-agent-sdk`, `claude-agent-sdk`) runs the same engine programmatically. It bundles the Claude Code binary and needs `ANTHROPIC_API_KEY`.

### Hooks

- **Events** (34 listed): SessionStart, Setup, UserPromptSubmit, UserPromptExpansion, PreSkillShellCommand, PreToolUse, PermissionRequest, PermissionDenied, PostToolUse, PostToolUseFailure, PostToolBatch, Notification, MessageDisplay, SubagentStart, SubagentStop, TaskCreated, TaskCompleted, Stop, StopFailure, TeammateIdle, InstructionsLoaded, ConfigChange, CwdChanged, DirectoryAdded, FileChanged, WorktreeCreate, WorktreeRemove, PreCompact, PostCompact, PreModelSwitch, PostModelSwitch, Elicitation, ElicitationResult, SessionEnd.
- **Handler types:** `command`, `http`, `mcp_tool`, `prompt`, `agent` (experimental). `onFailure: "block"` needs 2.1.295 or later, and 2.1.328 for `mcp_tool`.
- **Exit codes:** 0 is success and JSON is parsed. 2 is a blocking error on events that can block, with stderr as the reason. Other codes are non-blocking. Exit 2 blocks a PreToolUse call and a prompt, stops Claude from stopping on Stop, and is ignored for Notification. On PostToolUse the tool has already run.
- **PreToolUse decisions:** `hookSpecificOutput.permissionDecision` is `allow`, `deny`, `ask` or `defer`, with `permissionDecisionReason`, `updatedInput` and `additionalContext`. When hooks disagree the order is deny, then defer, then ask, then allow. `additionalContext` at the top level is silently ignored.
- **Matchers:** `*`, empty or omitted matches all. Letters, digits, `_`, `-`, spaces, commas and `|` are exact names or lists. Anything else is an unanchored JavaScript regex. Matching is case-sensitive, and an event without matcher support ignores the matcher silently.
- **SessionStart** matchers are `startup`, `resume`, `clear`, `compact` and `fork`. It can return `additionalContext`, `initialUserMessage`, `sessionTitle`, `watchPaths` and `reloadSkills`.
- **Notification** matcher values: `permission_prompt` (after about six seconds), `idle_prompt` (about 60 seconds after a reply), `auth_success`, `elicitation_dialog`, `agent_needs_input`, `agent_completed` and others.
- **Where hooks live:** `~/.claude/settings.json`, `.claude/settings.json`, `.claude/settings.local.json`, managed policy settings, plugin `hooks/hooks.json`, and skill or subagent frontmatter. `disableAllHooks` and `allowManagedHooksOnly` exist.
- **Notifications by OS:** macOS `osascript -e 'display notification "..." with title "..."'`, Linux `notify-send` (package `libnotify-bin` on Debian and Ubuntu), Windows a PowerShell dialog. A hook may instead return `terminalSequence` (OSC 9, 99 or 777) for terminals that support it.

## Lessons from the hook labs

The transcript spent about an hour on one hook that seemed not to fire. The causes were ordinary, and each is worth a check:

1. **Wrong matcher.** The hook was registered for `Bash` and the test used a file read. It must match `Read`.
2. **The hook ran and allowed the action.** The secrets hook only blocks names matching its own patterns and safety level. The test file name matched neither, so nothing was blocked and nothing was logged. A hook that logs only on a block looks dead when it allows.
3. **Edited the wrong copy.** The change went into the global hooks folder while the project used another.
4. **No visible trace.** `claude --debug` output was too noisy to find hook lines. The reliable proof was the hook's own log file once a block finally happened.

Checklist for any new hook:

- `/hooks` lists it under the right event and source.
- The matcher names the real tool (`Read`, `Edit`, `Write`, `Bash`), not a guess.
- Run the script by hand with a sample JSON payload on stdin and check the exit code and output.
- Make the hook log every decision, allow and deny, so silence means "never ran".
- Confirm one blocked case and one allowed case before trusting it.

## The MindStudio article, corrected

The article's useful idea is to re-inject core project rules after context compaction and at session start, so the agent does not drift. Its details are missing or loose: it names no events, gives no configuration, and calls "post-compaction" a hook type without naming it.

The documented way to do it:

- **At session start and after compaction:** a `SessionStart` hook. The `compact` matcher fires after a compaction. It returns `additionalContext` inside `hookSpecificOutput`.
- **Before compaction:** `PreCompact` can block compaction or prepare state. `PostCompact` also exists.
- Keep the injected text short, a condensed `identity-core.md` rather than all of AGENTS.md, and keep it accurate. The article's one real caveat applies: re-injecting a vague file only repeats the vagueness.

The article's numbers (an "18+" event count, "35 times" more tokens for MCP) have no method behind them. The official list has 34 events.

## Why this matters for an AI-native engineering setup

| Capability | What it gives this kit |
| --- | --- |
| PreToolUse and PermissionRequest hooks | Deterministic enforcement. A rule in CLAUDE.md is advice. A hook that denies is a control, and it can write an audit record. |
| SessionStart `compact` and PostCompact | Rules and ticket state survive long sessions, which suits one-ticket-per-worktree work. |
| Stop and Notification hooks | Human gates become visible: the lead is told when an approval or answer is needed instead of polling a terminal. |
| `/loop`, `CronCreate`, routines | Scheduled verification (CI status, evidence freshness, stale branches) without a custom scheduler service. |
| Headless mode and the Agent SDK | The same agent runs in CI and scripts, with permissions set by flags. |
| `--output-format json` with `--json-schema` | Machine-readable results that fit the evidence files in `tickets/<id>.evidence.json`. |
| Output styles | Presentation only. Low value for engineering rules, because a custom style changes the system prompt. |

## What this repository has today

| Area | On `main` |
| --- | --- |
| PreToolUse hook | `providers/claude/settings/hooks/block-destructive.sh`, matcher `Bash` only. Blocks `rm -rf`, force push, `git reset --hard` and `sudo`. |
| PostToolUse hook | `post-edit-check.sh` on `Edit|Write`, runs Biome when present. |
| Stop hooks | Static echo reminders, plus the scope-guard hook in `packs/review-loop/hooks.claude.json`. |
| Supervised profile | `providers/claude/profiles/supervised/` has a PreToolUse, a SessionStart, a PostToolUse hook and `hooks/audit-event.py`. |
| Hook registration | `providers/claude/settings/hooks.fragment.json`, merged by the legacy installer. The safe projector allows only static echo Stop hooks. |
| Not present | A SessionStart `compact` hook. Notification hooks. A hook self-test. Any document on `/loop`, scheduled verification or headless CI recipes. Any use of PreCompact, PostCompact, FileChanged or WorktreeCreate. |

## Proposed additions

Each item is sized to be one pull request and carries its own acceptance check. Order is by value and risk.

1. **Hook self-test and debugging guide** (low risk). Done: `tools/hook_selftest.py` and `docs/hook-debugging.md`. Add `tools/hook_selftest.py` that feeds sample JSON payloads to each hook script and asserts exit codes and JSON output, plus `docs/hook-debugging.md` from the checklist above. Acceptance: allowed and blocked cases pass for `block-destructive.sh` and `post-edit-check.sh`, run in CI.
2. **Secrets-protection PreToolUse hook** (medium; partly done: `protect-paths.sh` denies credential paths and `secret-scan.sh` warns on credential-shaped output; the decision log and safety levels are not built). Extend beyond Bash: a script for `Read|Write|Edit|Bash` that denies sensitive paths and commands through `permissionDecision: "deny"`, logs every decision, and has safety levels. Register it in `hooks.fragment.json`. Pair it with `permissions.deny` for the static paths, since the hook adds pattern matching and an audit trail. Acceptance: a read of a `.env` file is denied, a read of a normal file is allowed, both are logged.
3. **SessionStart `compact` re-injection** (medium). A hook with matcher `compact` (and `startup`) that returns a condensed `identity-core.md` as `additionalContext`, plus a template for it in the pack. Acceptance: after a manual compaction the injected text is present, checked in a disposable project.
4. **Notification hooks, opt-in** (low). A provider fragment, not installed by default, with per-OS commands for `permission_prompt` and `idle_prompt`. Acceptance: documented and tested on the one OS available.
5. **Scheduling and headless recipes** (low). Add the verified `/loop`, `CronCreate` and routine patterns, and CI recipes for `claude -p` with `--allowedTools`, `--permission-prompts none` and `--output-format json`, including the `--bare` warning. Acceptance: docs only, every flag traced to the official page.
6. **Event-driven MCP automation design** (medium). Port the closed PR #167 now that its hook names are verified: PostToolBatch, FileChanged, WorktreeCreate and PostCompact all exist, and `mcp_tool` is a documented handler type with `onFailure` support from 2.1.328. Re-check the version claims against the changelog first.
7. **MCP readiness check** (medium). Port the closed PR #155 only after verifying its Claude Code version thresholds and environment variable names, and re-basing it on the pinned `mcp.json`.
8. **Hook configuration validator** (low). Check that every registered event name is in the documented list, every handler has its required fields, and every matcher uses a supported syntax.

Do not add: a code review or `/security-review` integration until the official behavior and cost are confirmed, a custom output style for engineering rules, or any hook that depends on a restart.

## Brief for an implementing agent

1. Read this document, `providers/claude/settings/hooks.fragment.json`, the three hook scripts under `providers/claude/settings/hooks/`, and `tests/packs/validate.py`.
2. Take one numbered item above. Do not combine items.
3. Work on a branch from `origin/main`. Run `./copy-into.sh <temp dir>` and `./copy-into.sh <temp dir> review-loop`, the three validators and the installer tests before opening a pull request.
4. For every hook: register it for the correct event and matcher, make it log each decision, and test one allowed and one blocked case by feeding JSON on stdin. Never run a hook test against a real package manager or a real project.
5. Do not use `--bare` where a hook is meant to enforce something.
6. Report any claim you could not verify against the official pages instead of stating it as fact.

## Unverified or open

- `/security-review` and code review behavior, plan and cost.
- The `hookEventName` field requirement in SessionStart JSON output, and the exact shape of `additionalContext` handling for `compact`. Verify with a disposable test before relying on it.
- `--max-turns` and an effort flag for `-p`.
- Whether CLAUDE.md moves out of the system prompt under a custom output style.
- The end of the hooks reference (SessionEnd, PreCompact, PostCompact, ElicitationResult sections) was not read.

## Ideas taken from aitmpl mods

Only the useful part of each mod was taken. No mod was installed.

| Source mod | Taken | Left out |
|---|---|---|
| `protected-paths-guard` | `protect-paths.sh` for credential files | Lockfile and CI file protection: this repo edits workflows legitimately. Set `PROTECTED_PATHS` per project. |
| `secret-redactor` | `secret-scan.sh` credential patterns, as a warning | Redaction before the model reads output. That needs the mod's `tool.call` hook, which only Claude Code mods provide. |
| `human-gate` | Not taken. `block-destructive.sh` already holds the destructive and protected-branch cases. | Money, outbound and SQL categories. |
| `universal-audit-log`, `turn-inspector`, `agent-flow`, `stack-viewer`, `ratchet` | Not taken yet. | Backlog: audit-log schema, stack report, size ratchet. |
