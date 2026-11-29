# Claude Ultra Engineering Efficiency

Status: Phase C1 contract foundation. This is a Claude Code subscription-only optimization workstream, not a running usage collector, quota API, orchestrator, or dashboard.

## Objective

Increase verified engineering output from one Claude Ultra subscription by reducing avoidable work per successful task, routing work to the least-capable suitable Claude model, preserving useful prompt-cache reuse, and measuring outcomes.

Scope is deliberately single-provider:
- One explicitly selected Anthropic Claude subscription account per run. The original C1-C7 efficiency baseline is Ultra-oriented; C8 adds release compatibility for other tiers only when P8/P9 evidence verifies the selected account.
- Claude Code is the execution surface.
- No Grok, Codex, second Claude account, or separately billed API execution.
- Local scripts, Claude Code hooks, session metadata, and repository contracts may be used.
- If authentication switches to API billing, stop subscription-only execution and report the mode mismatch.

## Repository and runtime boundaries

This repository is the reusable distribution plane. It owns architecture, schemas, fixtures, policy packs, skills, and validation contracts.

The separate AI Coding Hub runtime owns session ingestion, task/run records, subscription allowance observations, orchestration, persistent telemetry, and the operator dashboard. Implement runtime services in the separate Hub repository, not under this template repository's core, provider, or pack directories.

Engineering OS remains the authority for task state, dependencies, approvals, and evidence. Agent Intelligence owns role/profile and routing policy. The Hub records execution and usage events. Project Git remains the source of truth for source code and Project Brain context.

## Operating invariants

1. One explicitly selected Claude subscription account is the execution identity for a run; no account rotation or quota pooling is allowed.
2. Claude Code subscription usage and Anthropic API billing are separate modes; never silently fall back from one to the other.
3. API credits, if present, are not treated as Claude Code subscription allowance.
4. Token counts are workload telemetry, not a direct measurement of subscription quota consumption.
5. Remaining allowance is recorded only from an explicitly observed supported source, with timestamp and provenance. Never infer it from token counts.
6. Model aliases are configuration, not permanent model IDs. Validate supported aliases and resolved IDs against the installed Claude Code version and current official model availability.
7. Do not hardcode unreleased or unverified model names.
8. Keep prompt and response bodies, source code, credentials, and private Brain content out of usage telemetry.
9. Cache reads are not automatically waste. Preserve useful stable-prefix cache reuse; reduce duplicate exploration and unnecessary context.
10. Parallel agents share the same Ultra allowance. Concurrency is a throughput trade-off, not additional quota.
11. Escalate only for capability/quality failures. Do not escalate environment, missing-input, permission, or flaky-test failures as model failures.
12. Human approval remains required for destructive operations, push, PR publication, merge, release, deployment, and secrets.

## Model routing policy

Use logical aliases that are verified at runtime.

| Task class | Preferred route | Examples |
|---|---|---|
| Mechanical / low risk | Haiku | symbol lookup, bounded file discovery, simple summaries, metadata extraction |
| Most coding and high-impact implementation | Opus (resolve the current release at runtime) | default coding recommendation when the selected account exposes the exact alias |
| Large, open-ended tasks | Fable 5.2 (`claude-fable-5-2`) | requires CLI v2.1.321+, exact `/model` evidence, and separate Fable usage evidence |
| Routine lower-risk work | Sonnet or Haiku | only when explicitly selected by task policy and observed in `/model` |
| Exceptional unresolved work | Manual escalation to strongest currently available Claude model | only after a documented failed attempt and advisor approval |

The router considers task complexity, risk, scope size, repository familiarity, acceptance criteria, and prior failure evidence. It must not route solely from estimated file count.

Record requested alias and resolved model ID per run. If an alias is unsupported, fail closed and request a supported mapping rather than silently changing providers or billing mode.

## Concurrency policy

- Start with one primary session and at most two concurrent workers.
- Increase to three concurrent workers only after controlled benchmark evidence shows higher successful-task throughput without unacceptable rework or allowance exhaustion.
- Do not run more workers merely because the CLI permits it.
- Parallelize only independent tasks with disjoint owner_files and explicit dependencies.
- Use one isolated Git worktree per concurrent implementation task.
- Keep reviewers read-only and verification commands allowlisted.
- Do not allow workers to merge or publish branches.

## Context and cache policy

- Keep stable instructions and reusable project conventions in stable, versioned files.
- Keep volatile task details out of stable instruction prefixes.
- Retrieve only relevant project docs, ADRs, code references, and task evidence.
- Do not repeatedly scan the same repository areas when a verified index or prior exploration result is still valid.
- Do not paste full transcripts or whole repositories into every worker.
- Record context package references, revisions, estimated token budget, omissions, and retrieval reason.
- Preserve useful cache reads; measure duplicate context and cache creation separately.
- Avoid unnecessary conversation resets that destroy useful context, but compact or hand off when context becomes noisy or task boundaries change.

## Measurement model

Measure engineering output, not raw token volume alone.

Primary metrics:
- successful tasks per observed subscription allowance interval;
- tokens per successful task, separated into input, output, cache creation, and cache reads;
- task completion latency;
- first-pass verification rate;
- rework and regression rate;
- human interventions;
- duplicate exploration and repeated tool calls;
- concurrency throughput and failure rate.

Report API-equivalent cost only as an explicitly labeled estimate. It is not the $200 subscription charge and does not represent actual Ultra quota use.

For controlled comparisons, baseline and optimized runs use the same golden task set and repository revision, acceptance criteria, and verification commands. Compare quality and rework before declaring token savings. Report sample size and uncertainty. Do not claim productivity gains from synthetic fixtures.

## Historical workload profile

A prior user-provided report showed a cache-heavy workload. For public repository documentation, only a normalized and redacted distribution is retained; absolute token counts, spend, account identifiers, and raw session data are intentionally excluded.

| Category | Normalized share |
|---|---:|
| Cache reads | 97.10% |
| Fresh input | 1.69% |
| Cache creation | 0.85% |
| Output | 0.36% |

This is a historical workload-shape observation, not an Anthropic quota model or a target distribution. The initial optimization hypothesis is to reduce repeated exploration and avoidable context while preserving useful cache reuse.

## Claude Code 2.1.321+ release compatibility (C8)

C8 consumes the existing Phase 12 P8/P9 account-entitlement decision. It does not create another account inventory or usage evaluator. The exact model alias must be visible in `/model`; Fable additionally requires a separate Fable usage observation. The runtime adapter maps `claude-fable-5-2` to P9's normalized `fable` entitlement key while preserving the exact observed alias as separate evidence. P7 remains the usage pause/recovery authority and Phase 13 remains the capacity authority.

The release capability catalog covers 16 behaviors: Fable 5.2 tier/usage gates; guided and no-repository cloud sessions, secret forms, and routine effort selection; local `/storage`; `/usage` fixes; incremental message transmission; idle compaction and model-switch summaries; queued-message recovery; one-turn xhigh `ultrathink`; `/auto-mode-setup`; working-directory write boundaries; fork/background subagent behavior; and explicit IDE extension management. Engineering review patterns are documented separately.

The catalog is release-note-derived. Runtime version, account, model, feature usage, and UI state must be observed on the operator's machine. This repository does not implement Claude Code desktop or the AI Coding Hub runtime.

## Phase boundaries

- C1: usage event and benchmark contracts, baseline definition, policy pack (this branch).
- C2: local Claude Code session/hook ingestion and subscription-mode detection.
- C3: explainable task classification and Claude model routing.
- C4: context package retrieval, handoff, deduplication, and cache-aware prompt construction.
- C5: bounded subagent orchestration and isolated worktree scheduling.
- C6: controlled benchmark harness, comparison reports, and dashboard data contracts.
- C7: rollout, allowance guardrails, operational runbooks, and continuous calibration.

A contract being present does not mean its runtime behavior is implemented. Report contract delivery and runtime/evidence delivery separately.
