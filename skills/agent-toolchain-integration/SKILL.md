---
name: agent-toolchain-integration
description: Evaluate and integrate external AI coding tools without duplicating platform ownership, weakening safety, or making unsupported cost and compatibility claims. Use when assessing or installing an external coding-agent harness, memory plugin, output compressor, model router, MCP server or provider hook.
---

# Agent toolchain integration

Use this skill when assessing or installing an external coding-agent harness, memory plugin, command-output compressor, model router, MCP server or provider hook.

## Required workflow

1. Read the repository architecture, platform implementation boundaries, provider execution matrix and relevant capability pack.
2. Identify the external tool's official repository, release, license, install channel, supported host versions, permissions, hooks, network access and data locations.
3. Map the capability to its existing platform owner:
   - Shared rules and role contracts: Core.
   - Provider loading and native configuration: provider adapters.
   - Task/dependency/approval/evidence state: Engineering OS.
   - Sessions, model routing, run attempts, budgets and audit: AI Coding Hub.
   - Reusable knowledge: Global Brain.
   - Project-specific knowledge and source: Project Brain.
4. Identify overlapping components. Prefer one source of truth for task state, one approved routing authority and a clearly scoped memory owner.
5. Pin the version and record install scope. Distinguish machine-global, user, project and session-level effects.
6. Review installer scripts and hooks before execution. Never run a remote shell script or package installer automatically from a planning task.
7. Use a disposable project or isolated worktree for the first install. Capture the before/after file list and configuration diff.
8. Verify uninstall/rollback, raw-output fallback, exit-code preservation, memory deletion/retention and permission boundaries where applicable.
9. Benchmark against a baseline with equivalent tasks, model, provider, environment and acceptance criteria.
10. Recommend keep/configure/remove with evidence, limitations and an explicit owner.

## Tool-specific guardrails

- **ECC:** Select individual agents, skills and hook profiles. Avoid importing a whole catalog without a capability gap analysis. Do not let ECC duplicate Engineering OS task state.
- **RTK:** Treat command-output savings as one component of input-token usage, not total cost savings. Preserve raw-output bypass and original exit codes.
- **Caveman:** Distinguish the concise-response skill from the local compression runtime. The skill changes output style and does not compress input context; its prompt consumes input tokens. The local Engine can compress selected repeated context/tool payloads, stores originals locally for recovery, and must fail open to original bytes when parsing/storage/size checks fail. Verify recovery and provider-reported token usage; local tokenizer counts are inferred. Start with ephemeral wrapping, inspect host configuration changes, and do not allow automatic model selection to bypass Hub routing policy.
- **Ponytail:** Prefer a skill-only pilot before enabling plugin hooks. Keep Core/project instructions authoritative; treat review/audit output as advisory; retain independent Review Loop verification. Disable optional ledger/task-name telemetry initially, leave webhooks empty, and do not import historical session transcripts. Review all lifecycle hooks and dependencies before plugin installation.
- **Claude-Mem:** Treat captured observations as untrusted, provenance-bearing memory candidates. Review local storage, screenshots, cloud sync, observer model, MCP exposure, retention and deletion. Never silently promote project/private memory to global scope.

## Required output

Produce a capability/overlap map, official source and exact version/license notes, host compatibility and install-scope matrix, permission/data-flow review, reversible pilot plan, benchmark configuration and raw evidence requirements, and keep/configure/remove decision with unresolved risks.

Do not claim a tool is installed, compatible, secure, cheaper or more accurate without direct verification.
