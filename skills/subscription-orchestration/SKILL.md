---
name: subscription-orchestration
description: Coordinate Claude Code and a supported Grok subscription coding-agent runtime with task contracts, worktree isolation, verification, review and approval gates. Use when a project is configured for subscription-only development with Claude Code as lead and Grok as a bounded implementer.
---

# Subscription orchestration

Use this skill when a project is configured for Claude Pro + Grok subscription-only development.

1. Read the repository README, ARCHITECTURE.md, shared AGENTS.md and project-specific instructions.
2. Confirm the selected autonomy mode and provider availability.
3. Ask Claude to define task boundaries, acceptance criteria and exact owner_files.
4. Assign bounded implementation to Grok only through a supported interactive subscription sign-in flow.
5. Use one worktree per task. Parallelize only disjoint owner_files and only within provider-supported concurrency.
6. Run project-declared verification commands and preserve exit codes.
7. Ask Grok for a fresh read-only review when useful; Claude reviews the actual diff and evidence.
8. Request human approval for merge, release, destructive actions and policy exceptions.

Never extract or reuse private subscription tokens, assume API access is included, or claim usage telemetry that the provider does not expose. Never mark a task complete without evidence.
