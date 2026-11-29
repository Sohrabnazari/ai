# Claude-only model routing policy

## Provider and billing boundary

- Use the single configured Anthropic Claude Ultra subscription.
- Do not invoke Grok, Codex, a second Claude account, or a separately billed API agent.
- Record billing mode for every run. If it is API or unknown, stop and request operator review; do not silently continue.
- Never count API credits as Claude Code subscription allowance.

## Logical model routes

Resolve aliases against the installed Claude Code version and current official model availability. Do not hardcode version-specific model IDs in shared policy.

| Work | Route | Guardrail |
|---|---|---|
| Mechanical discovery and simple bounded work | Haiku | Read-only or narrow scope |
| Most coding and complex implementation | Opus (resolve current Opus release at runtime) | Preferred coding route when exact alias and usage are verified; preserve P9 advisor/worker role constraints |
| Large, open-ended exploration and synthesis | Fable 5.2 (`claude-fable-5-2`) | Requires CLI v2.1.321+, exact `/model` evidence, and a separate Fable usage signal |
| Routine work where policy selects a lower-cost tier | Sonnet | Use only when explicitly selected by task policy and observed in `/model` |
| Exceptional unresolved work | Manual escalation | Record failed attempts and obtain advisor approval |

If a route is unavailable, fail closed and request a valid alias mapping. Do not switch providers or billing modes. Pro Fable promotion ended 2026-11-16; later Pro use requires explicitly enabled/approved usage credits. Max/Ultra use a separate weekly Fable limit, and any reset through 2027-03-08 must be visible in the selected account's Usage UI. Team tiers require explicit organization/admin evidence.

## Routing inputs

Classify each task using complexity, risk, task class, scope, repository familiarity, and available evidence. Model selection must be explainable and recorded with the requested alias, resolved model ID, role, and reason.

## Escalation

Escalate only when the failure is attributable to reasoning or capability. Do not escalate environment failures, missing requirements, denied permissions, unavailable dependencies, or flaky tests as model failures.

Use at most one automatic retry at the same tier for transient execution errors. Stronger-model escalation requires a concise failure summary and explicit policy match.

## Concurrency

Start with at most two concurrent workers. Each worker must have disjoint owner_files and an isolated Git worktree. Increase to three only after benchmark evidence demonstrates a net throughput improvement with comparable quality and acceptable allowance use.
