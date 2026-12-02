# Advanced Claude Code controls

These are optional, user-controlled settings for experienced users. They are separate from the default settings examples because some controls are strict, version-dependent, or can prevent a session from starting.

## Recommended application order

1. Read the current settings reference and confirm the installed Claude Code version supports each key.
2. Back up `~/.claude/settings.json`.
3. Merge `advanced-control.settings.json` into the user settings file; do not replace existing `permissions`, `hooks`, `env`, or `statusLine` objects wholesale.
4. Test in a disposable repository. Use `/status` and `claude doctor` to confirm loaded settings and catch rejected keys.
5. Keep the pipeline hook in `pipeline/settings.pipeline.example.json` separate; merge both hook arrays if enabling both.

## Included strict profile

`advanced-control.settings.json` is a conservative strict profile:
- High effort, with an xhigh ceiling where the selected model supports it.
- Larger Bash output capture (128,000 characters) and 365-day local session retention.
- Default permission mode; no blanket edit acceptance.
- Disable permission-bypass mode.
- Deny operations that would otherwise wait for an unattended permission prompt.
- Restrict file reads to working directories.
- Require the sandbox to start; prohibit unsandboxed command fallback.
- Allow Bash auto-approval only inside the sandbox.
- Trigger compaction at 75% context and configure background-task/stall/command timeouts.

This profile is intentionally strict. `blockReadsOutsideWorkingDirectories` can prevent access to shared files outside the current worktree. `failIfUnavailable` can stop startup when the host lacks sandbox dependencies. Test before adopting globally. The profile deliberately omits `blockWritesOutsideWorkingDirectories` because worktree creation and exit flows can be affected.

## Additional controls worth knowing

| Control | Use | Trade-off |
|---|---|---|
| `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=75` | Compact earlier to preserve room for long tool outputs | More frequent compaction |
| `CLAUDE_AUTO_BACKGROUND_TASKS=1` | Move long-running subagent tasks into background after the configured threshold | Parent must poll and collect results |
| `CLAUDE_ASYNC_AGENT_STALL_TIMEOUT_MS=900000` | Allow slower async agents up to 15 minutes before stall handling | Slower detection of genuinely stuck work |
| `BASH_DEFAULT_TIMEOUT_MS=300000` | Give build/test commands a five-minute default | Long commands can hold a session longer |
| `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` | Try experimental agent teams | Experimental; not required for the repository's DAG/worktree approach |
| `CLAUDE_CODE_DISABLE_FILE_CHECKPOINTING=1` | Disable file checkpoints | Not recommended; reduces recovery options |
| `DISABLE_TELEMETRY=1` | Disable telemetry and feature-flag fetching | Can affect feature-flag-dependent features; already present in the existing user example |
| `CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY=1` | Disable session feedback surveys | No execution-control benefit |

`BASH_MAX_OUTPUT_LENGTH` is the older environment-variable control; prefer the `bashOutputMaxChars` setting in the current config. Do not set both without a specific reason.

## Hooks are enforcement points, not the whole security model

- `PreToolUse` can block or ask before a tool call.
- `PostToolUse` can run format/lint checks after edits.
- `TaskCompleted` can reject task completion when acceptance checks fail.
- `Stop` can remind the session to complete review/evidence work, but it is not a durable pipeline database.
- Use the pipeline state machine for ordered transitions; use permissions and sandboxing for access control.

The pipeline guard only inspects matching Claude Code Bash calls. It is not a substitute for OS-level isolation, branch protection, CI required checks, or deployment approvals.

## Official references

- [Settings](https://code.claude.com/docs/en/settings)
- [Settings reference](https://code.claude.com/docs/en/settings-reference)
- [Environment variables](https://code.claude.com/docs/en/env-vars)
- [Permissions](https://code.claude.com/docs/en/permissions)
- [Hooks](https://code.claude.com/docs/en/hooks)
