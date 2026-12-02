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
| Routine implementation and tests | Sonnet | Default implementation route |
| Complex debugging, architecture, high-impact review | Opus | Require a concrete complexity/risk reason |
| Exceptional unresolved work | Manual escalation | Record failed attempts and obtain advisor approval |

If a route is unavailable, fail closed and request a valid alias mapping. Do not switch providers or billing modes.

## Routing inputs

Classify each task using complexity, risk, task class, scope, repository familiarity, and available evidence. Model selection must be explainable and recorded with the requested alias, resolved model ID, role, and reason.

## Escalation

Escalate only when the failure is attributable to reasoning or capability. Do not escalate environment failures, missing requirements, denied permissions, unavailable dependencies, or flaky tests as model failures.

Use at most one automatic retry at the same tier for transient execution errors. Stronger-model escalation requires a concise failure summary and explicit policy match.

## Concurrency

Start with at most two concurrent workers. Each worker must have disjoint owner_files and an isolated Git worktree. Increase to three only after benchmark evidence demonstrates a net throughput improvement with comparable quality and acceptable allowance use.
