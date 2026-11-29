# Claude Code 2.1.321+ release capability policy

## Account selection and model routing

- Use one explicitly selected Claude subscription account per run. Do not rotate accounts or pool allowances.
- P8/P9 is the entitlement authority: verify authentication, current plan, exact model alias in `/model`, and authoritative usage before routing.
- A plan tier does not grant model access or remaining quota.
- For most coding, prefer the verified `opus` route (the release notes recommend Opus 5.5). Use Fable 5.2 for large, open-ended work only when `claude-fable-5-2` is present in fresh `/model` evidence and a separate Fable usage signal is available.
- The Fable alias requires Claude Code v2.1.321 or later. Map its P9 feature-entitlement key to `fable`, but independently verify the exact `claude-fable-5-2` alias in `/model`. If the CLI or alias is missing, block that route; do not silently substitute API billing or another provider.
- Pro Fable promotion ended 2026-11-16; later Pro use requires explicitly enabled/approved usage credits. Max/Ultra have a separate weekly Fable limit, and any reset through 2027-03-08 must be visible in the selected account's Usage UI. Team tiers require explicit organization/admin evidence.

## Cloud environment setup

- Present dependencies, requested network domains, and environment changes for review before applying.
- Require explicit approval for each new domain.
- API keys are entered through a host-managed form. The model must never receive or log the key value.
- Reuse approved environment configuration in later sessions, while keeping secrets outside Git and model context.
- A failed setup script is surfaced as degraded setup; it must not grant broader permissions or automatically block session creation.
- Cloud sessions can start without a repository (2.1.318); do not attach/create one implicitly.
- Cloud routines expose effort selection when created or edited (2.1.312); do not silently rewrite existing routine settings.

## `/storage`

- Treat worktree removal as destructive local filesystem work.
- Show the selected worktree, age, size, dirty state, and exact impact.
- Uncommitted changes are lost with a removed worktree; require commit/backup or explicit discard approval.
- Preserve sessions, conversations, branches, and Git history. Never remove worktrees automatically based only on age.

## Working-directory write boundary

- `permissions.blockWritesOutsideWorkingDirectories` (2.1.314) can block Write, Edit, and NotebookEdit outside approved working directories.
- It does not constrain shell commands, MCP tools, or hooks. Never describe it as a complete sandbox; retain worker isolation and command permissions separately.

## `/usage` and fix workflow

- Distinguish provider-reported subscription usage from token telemetry and API-equivalent estimates.
- Pressing `f` initiates a proposed optimization and can apply `/effort auto` for the current workflow, not blanket write permission.
- Show the proposed `CLAUDE.md` diff before writing it; require approval.
- Never enable usage credits, API billing, or a more expensive execution path without explicit approval.

## Session and context continuity

- Idle compaction is a cache-efficiency feature, not quota accounting. Preserve the summary and expose the configuration opt-out.
- Before switching to a model with a smaller context limit, summarize with the current model and carry forward the summary.
- Restore queued local-session messages after restart using stable IDs and idempotent acknowledgement; never duplicate already executed messages.
- Where supported, send only new conversation messages instead of resending the full history; preserve required context and do not equate payload reduction with quota savings.
- Desktop and VS Code fork subagents are enabled by default from 2.1.302 and inherit the full conversation; account for the inherited context and preserve disjoint file ownership.
- Background subagent status updates use shorter notes from 2.1.316. The reported ~5% reduction is a test observation, not a guaranteed saving.

## IDE extension management

- From 2.1.318, do not expect Claude Code to install/update the IDE extension automatically when started in an IDE terminal.
- Use `/ide` from an outside terminal or the editor's extension manager.

## One-turn high effort

- `ultrathink` requests xhigh effort for the current turn only.
- It must not mutate the session-wide effort setting.
- Reserve it for genuinely difficult reasoning; record the one-turn override in sanitized telemetry if supported.

## `/auto-mode-setup`

- Draft trust allowlists from project remotes and recent command history; do not auto-approve them.
- Show repositories, domains, and cloud-storage scopes separately.
- Require explicit approval before writing `~/.claude/settings.json`.
- Reject wildcard domains, broad filesystem access, and all secret/token values.
