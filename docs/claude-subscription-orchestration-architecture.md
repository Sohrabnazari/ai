# Phase 11 — Claude Subscription Orchestration & Efficiency

## Purpose

Route engineering work across Claude Code capabilities to maximize verified work from one Claude subscription allowance. This phase is Claude-only: no other model providers and no separately billed API agent execution.

This repository remains the distribution and contract layer. The AI Coding Hub owns runtime sessions, durable task state, workers, approvals, and usage aggregation. Do not add server code, secrets, databases, or private Brain data here.

## Non-negotiable constraints

- Use one Claude subscription identity as the only execution and billing path.
- Authenticate Claude Code through the subscription session. Never fall back to `ANTHROPIC_API_KEY`, API billing, external providers, or separately billed agent execution.
- Subagents share the same subscription allowance; concurrency does not create independent quota pools.
- Discover model aliases and capabilities from the installed Claude Code runtime. Static aliases in this repository are candidates, not account availability evidence.
- Start with Haiku, Sonnet, and Opus tiers, but require runtime verification before enabling a tier. Do not hard-code dated model IDs or speculative tiers.
- If subscription authentication cannot be confirmed, stop instead of silently switching billing modes.
- Human approval is required for merges, production changes, destructive actions, and high-impact financial/data-integrity changes.

## System boundary

| Concern | Source of truth |
|---|---|
| Global and Project Brain knowledge | Brain repositories and provenance contracts |
| Task state, dependencies, ownership, approvals, evidence | Engineering OS |
| Session orchestration, routing, retries, run logs | AI Coding Hub runtime |
| Claude Code model/CLI capabilities | Runtime-discovered capability snapshot |
| Reusable schemas, policies, prompts, templates | This repository |
| Actual subscription allowance | An authoritative account/product source, only if exposed |
| Token counts, latency, retries, validation | Claude Code/session telemetry |

Never conflate token telemetry with actual subscription quota. Token counts and API-equivalent cost estimates are diagnostics, not subscription balance or remaining allowance. Every measurement must include source and confidence.

## Routing pipeline

1. Normalize the task into domain, scope, complexity, uncertainty, autonomy, and risk.
2. Retrieve and rank existing skills by intent, stack, workflow, and confidence. Reuse the skill registry; do not duplicate skill content.
3. Score capability demand, blast radius, cross-file scope, uncertainty, and security/financial impact.
4. Select the least expensive capable runtime-verified tier. Risk floors override low complexity.
5. Dispatch bounded work with acceptance criteria, allowed paths, artifacts, and explicit non-goals.
6. Verify independently using diffs, exit codes, tests, type checks, lint, builds, and acceptance evidence.
7. Classify failures: environment, missing information, unclear requirements, tool failure, implementation, reasoning, or critical regression.
8. Escalate Haiku → Sonnet → Opus only when evidence indicates insufficient model capability. Do not treat environment failures as reasoning failures.
9. Record outcomes and propose policy changes; never silently self-modify routing policy.

## Default role policy

| Task shape | Default tier | Notes |
|---|---|---|
| Classification, quick exploration, concise summaries, isolated low-risk review | Haiku | Prefer read-only |
| Routine implementation, tests, API integration, bounded refactoring | Sonnet | Default builder |
| Architecture, cross-package changes, difficult debugging, high-risk review | Opus | Advisor/escalation |
| Unresolved reasoning after Opus | Not configured | Human decision before adding another tier |

Roles are not models. Review runs in a fresh read-only context. Critical banking, financial, security, privacy, or destructive changes require Opus-level review plus human approval regardless of implementation tier.

## Orchestration and safety

- Build a dependency DAG and parallelize only independent tasks.
- Start with at most two concurrent workers; increase only after benchmark evidence.
- Enforce non-overlapping `owner_files` or exclusive worktree/path leases for concurrent writers.
- Workers do not merge, publish releases, change policy, or mark tasks complete.
- Allow at most two retries; each retry requires a classified failure and a changed corrective action.
- Stop on critical regressions, credential ambiguity, unexpected billing mode, destructive operations, or missing approval.
- Keep merge approval human-controlled. Never auto-deploy to production.

## Usage intelligence

Capture one append-only event per attempt: task/project/run/session/parent-agent IDs, role, selected alias, resolved runtime model when available, capability snapshot, subscription authentication, token categories, duration, retry/escalation, validation outcomes, human interventions, measurement source, timestamp, and confidence.

Report separately:
- measured token usage;
- estimated API-equivalent cost, only with a versioned pricing source;
- actual subscription usage/allowance, only from an authoritative supported account source.

Primary metrics: verified successful tasks, tokens per verified success, first-pass verification, rework/interventions, escalation by failure category, median/p95 duration, cache ratios, worker utilization, and ownership conflicts.

Cache reads are not automatically waste. Preserve prompt-cache reuse; investigate duplicate exploration and context construction before optimizing cache reads.

## Optimization hypothesis

Target a 25% reduction in measured token usage per verified successful task. This is an experiment target, not a guarantee. If quality and duration remain constant, the arithmetic throughput implication is approximately 33% more successful tasks per fixed token budget. Validate with golden tasks; never infer subscription quota from token arithmetic.

Do not commit private usage exports or account data to this public repository. Import a sanitized, explicitly approved baseline into runtime analytics when that system exists.

## References

- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents)
- [Claude Code settings](https://code.claude.com/docs/en/settings)
- [Claude Code hooks](https://code.claude.com/docs/en/hooks)
- [Claude Code CLI reference](https://code.claude.com/docs/en/cli-reference)
