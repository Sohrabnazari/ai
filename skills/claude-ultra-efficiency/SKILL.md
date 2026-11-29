---
name: claude-ultra-efficiency
description: Optimize Claude Code under one explicitly selected, verified subscription account using account-aware model routing, release capability controls, cache-aware context handling, and evidence-based benchmarks.
---

# Claude Ultra Engineering Efficiency

Use this skill when planning or executing work intended to maximize verified engineering output from one Claude Ultra subscription.

## Hard constraints

- One explicitly selected Anthropic Claude subscription account per run. Do not rotate accounts or pool quotas. C1-C7's original efficiency baseline remains Ultra-oriented; C8 release behavior is gated by the selected account's verified tier.
- Claude Code subscription authentication only; no Grok, Codex, second Claude account, or separately billed API agents.
- Verify billing mode before work when the environment exposes that information. Stop if API billing is active or the mode is unknown.
- Never infer subscription allowance from token counts or API-equivalent costs.
- Never include prompts, responses, source code, credentials, or private Brain content in telemetry.
- Keep push, PR publication, merge, release, deployment, secrets, and destructive actions approval-gated.

## Before starting a task

1. Read the project's canonical AGENTS.md, CLAUDE.md, and relevant Project Brain documents.
2. Inspect task acceptance criteria, base SHA, owner files, dependencies, and required verification.
3. Classify complexity, risk, task type, and scope.
4. Select a verified Claude model alias:
   - Haiku for mechanical discovery and bounded low-risk work.
   - Sonnet for routine implementation and tests.
   - Opus for complex debugging, architecture, or high-impact review.
   - Escalate exceptionally only after documenting why lower-tier work failed.
5. For most coding, prefer the verified `opus` route. Use `claude-fable-5-2` only for large open-ended tasks when Claude Code is v2.1.321+ and fresh `/model` plus separate Fable usage evidence permit it.
6. Record the selected alias and route reason. Do not assume model aliases or model IDs are permanent; verify availability.

## Context handling

- Retrieve only relevant files and decisions.
- Reuse exploration only when the source revision matches the current task base.
- Preserve stable reusable context and useful prompt-cache reuse.
- Avoid duplicate parent/child exploration.
- Keep volatile task details out of stable instruction prefixes.
- Write concise, structured handoffs instead of carrying unrelated conversation history.

## Claude Code release features

- Cloud sessions: review dependency/domain requests; API keys must be entered in a host-managed form the model cannot read.
- `/storage`: inspect dirty worktrees and disk impact; uncommitted changes are lost on deletion, so require explicit confirmation.
- `/usage`: treat `f` as a proposed fix. Preview and approve any `CLAUDE.md` edit; never enable paid credits automatically.
- Idle compaction and model-switch summaries are context-preservation features, not quota evidence.
- Restore queued local messages idempotently after restart.
- `ultrathink` is a one-turn xhigh override; do not persist it as session effort.
- `/auto-mode-setup` drafts narrow trust scopes and requires approval before writing `~/.claude/settings.json`; reject wildcards and secrets.
- Cloud sessions may run without a repository and may continue in degraded mode after setup-script failure; review dependencies and domains before approval.
- Cloud routines expose effort selection on create/edit; avoid silently changing existing routines.
- `permissions.blockWritesOutsideWorkingDirectories` blocks file-write tools only, not shell commands, MCP tools, or hooks.
- Fork subagents inherit full conversation context; background status updates use shorter notes, but reported usage savings are not guaranteed.
- Send only new conversation messages where supported; preserve context and do not infer quota savings from payload reduction.
- IDE extension install/update is explicit through `/ide` outside the IDE terminal or the editor's extension manager.

## Parallel execution

- Begin with one worker; use two only for independent tasks.
- Require disjoint owner_files, explicit dependencies, and isolated worktrees.
- Do not increase to three concurrent workers without benchmark evidence.
- Workers do not merge, push, publish PRs, or change task state to done.

## Measure results

For every benchmark cohort, use the same task set, repository revision, acceptance criteria, and verification commands.

Track input, output, cache creation, cache reads, elapsed time, verification, rework, regressions, and human interventions separately.

Primary efficiency metric: tokens per verified successful task. Secondary metrics: successful tasks per allowance observation interval, latency, first-pass verification, and rework.

Report synthetic data as synthetic. Report API-equivalent cost only as an estimate, never as the subscription bill or quota consumption.
