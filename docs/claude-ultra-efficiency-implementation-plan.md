# Claude Ultra Engineering Efficiency — implementation plan

## Scope

One Claude Ultra subscription, one Anthropic account, Claude Code execution, no other AI subscriptions, no separately billed API agents. This repository contains reusable contracts and policy; the separate AI Coding Hub runtime implements collectors, orchestration, storage, and UI.

## Eight phases

| Phase | Milestone | Deliverables | Exit criteria | Initial state |
|---|---|---|---|---|
| C1 | Usage intelligence and baseline contracts | Architecture, event schema, benchmark schema, fixtures, validator, Claude-only policy pack | Schemas/fixtures validate; privacy and billing-mode invariants are explicit | Complete — repository contract only |
| C2 | Usage ingestion and subscription reconciliation | Local session/hook collector, normalized event pipeline, billing-mode detection, allowance observation adapter | Events are append-only; no transcript content; subscription and API modes cannot be confused | Planned |
| C3 | Intelligent Claude model routing | Task classifier, risk/complexity rubric, alias registry, routing audit, escalation policy | Every route is explainable; unsupported aliases fail closed; no cross-provider fallback | Planned |
| C4 | Context and prompt-cache optimization | Project index integration, task-scoped retrieval, context package builder, session handoff, duplicate-work detection | Golden retrieval tasks show less redundant context without lower task quality; useful cache reuse retained | Planned |
| C5 | Agent orchestration and concurrency | Native Claude Code subagent orchestration, dependency DAG, ownership checks, worktree lifecycle, retry/cancellation | Two-worker baseline validated first; three-worker mode enabled only with evidence; no overlapping write scopes | Planned |
| C6 | Benchmarking and performance analytics | Golden task suite, baseline/optimized runner, quality scoring, usage aggregation, report/chart data | Repeatable runs compare equivalent tasks and include quality, rework, latency, and sample size | Planned |
| C7 | Operational rollout and continuous optimization | Usage guardrails, alerts, runbooks, rollback, dashboard integration, monthly calibration | Subscription-only mode verified; budget/allowance controls tested; human approvals enforced | Planned |
| C8 | Claude Code 2.1.321+ release capability integration | Fable 5.2 account gates, cloud environment approvals, `/storage`, `/usage`, session continuity, one-turn xhigh, auto-mode trust controls, capability registry | Nine feature contracts validate; P8/P9 evidence remains authoritative; runtime behavior is verified only in the separate Hub/Claude Code environment | In progress — contract artifacts staged |

## Dependencies

- C1 precedes every other phase.
- C2 provides trustworthy usage events for C3–C6.
- C3 depends on Agent Intelligence agent-profile and provider-compatibility contracts (A2/A6).
- C4 depends on the context-package contract (A4) and canonical Brain/Project Brain access boundaries.
- C5 depends on Engineering OS ownership/concurrency contracts (E2/E3) and Hub worker preflight (H0).
- C6 depends on C2–C5 and the Agent Intelligence evaluation workstream (A7).
- C7 depends on C6 and the Hub runtime foundations (H1–H6).
- C8 consumes P8/P9 account/model/feature-usage decisions, P7 usage recovery, and Phase 13 capacity evidence; it does not duplicate those authorities.

## C8 release capability scope

C8 has twelve contract subphases: (1) versioned release capability registry and schema; (2) Fable 5.2 routing with exact alias, plan-aware promotion windows, and separate usage evidence; (3) cloud environment approval, no-repository sessions, routine effort selection, domain allowlisting, and host-managed secret form; (4) local storage cleanup and dirty-worktree safeguards; (5) usage recommendations with diff-before-write approval; (6) incremental message transmission, idle compaction, model-switch summaries, and queued-message recovery; (7) one-turn xhigh `ultrathink` without session-wide effort mutation; (8) `/auto-mode-setup` and working-directory write-boundary controls; (9) fork-subagent defaults and background-subagent efficiency; (10) IDE extension installation behavior; (11) engineering code-review and throwaway-worktree patterns; and (12) synthetic validation, pack/skill integration, and runtime handoff.

C8 contract artifacts are delivered in this PR (12/12); CI and owner review remain pending. Runtime feature verification remains 0/16. Fable eligibility is never inferred from a paid plan label: exact model visibility and separate Fable usage are required. The Pro/Team Standard promotional window ended 2026-11-16; Max/Ultra/Team Premium reset availability is bounded by 2027-03-08 and must be confirmed in the selected account's Usage UI. Team entitlements require explicit organization evidence.

## C1 implementation included in this repository branch

- Provider-neutral usage-event and efficiency-benchmark schemas.
- Synthetic fixtures that contain no private session data.
- Standard-library validator and CI integration.
- Claude-only capability pack with model-routing and context-efficiency policies.
- Installable Claude Ultra efficiency skill.
- Integrated roadmap and architecture references.

## Runtime work intentionally not included

Do not implement a second runtime in this template repository. The following belong in the separate AI Coding Hub:
- Claude Code session and hook collectors;
- persistent usage ledger and task/run joins;
- subscription allowance observations and account status;
- routing execution and subagent scheduler;
- context compilation service;
- benchmark execution service and dashboard.

The Hub must use documented/local supported telemetry sources. Do not scrape private endpoints, reverse-engineer subscription quota internals, or infer quota from token counts.

## Baseline and target calculations

For each successful task:
- total_tokens = input + output + cache_creation_input + cache_read_input
- tokens_per_successful_task = total_tokens / successful_tasks
- throughput_gain = (baseline_tokens_per_task / optimized_tokens_per_task) - 1
- quality_adjusted_gain is reported only when acceptance, tests, rework, and regression outcomes are comparable.

The earlier planning target of 25% lower usage per successful task implies 33.3% more tasks for a fixed usage budget under equal task mix and quality. It is a hypothesis, not a forecast. The benchmark must report observed results and confidence/sample size.

## Definition of done

- No private raw usage report, transcript, code, credential, or absolute personal spend is committed.
- Model IDs are discovered/verified at runtime and stored with each run.
- Subscription usage, API usage, and API credits are separate accounting dimensions.
- No provider fallback or API billing without explicit configuration and approval.
- Token metrics are not mislabeled as subscription allowance.
- Model routing, retries, concurrency, and escalation are auditable.
- Every optimization is evaluated against equivalent tasks and quality gates.
- Contract progress and runtime progress are reported separately.
