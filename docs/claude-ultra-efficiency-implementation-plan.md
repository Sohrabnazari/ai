# Claude Ultra Engineering Efficiency — implementation plan

## Scope

One Claude Ultra subscription, one Anthropic account, Claude Code execution, no other AI subscriptions, no separately billed API agents. This repository contains reusable contracts and policy; the separate AI Coding Hub runtime implements collectors, orchestration, storage, and UI.

## Seven phases

| Phase | Milestone | Deliverables | Exit criteria | Initial state |
|---|---|---|---|---|
| C11 | Usage intelligence and baseline contracts | Architecture, event schema, benchmark schema, fixtures, validator, Claude-only policy pack | Schemas/fixtures validate; privacy and billing-mode invariants are explicit | Complete — repository contract only |
| C12 | Usage ingestion and subscription reconciliation | Local session/hook collector, normalized event pipeline, billing-mode detection, allowance observation adapter | Events are append-only; no transcript content; subscription and API modes cannot be confused | Planned |
| C13 | Intelligent Claude model routing | Task classifier, risk/complexity rubric, alias registry, routing audit, escalation policy | Every route is explainable; unsupported aliases fail closed; no cross-provider fallback | Planned |
| C14 | Context and prompt-cache optimization | Context compiler and revision-bound task capsules; native read-only configuration audit; controlled RTK, Context Mode/Caveman and optional Serena/Headroom evaluations; compact handoffs | Golden tasks show less redundant context and lower total usage without quality regression; useful cache reuse and exact evidence retrieval retained | Planned — detailed adoption plan linked below |
| C15 | Agent orchestration and concurrency | Native subagent scheduling, context-capsule dispatch, dependency DAG, ownership checks, isolated worktrees, bounded retries/cancellation and opt-in swarm evaluation | Two-writer baseline validated first; three-worker mode only after Phase 13 capacity evidence; swarm justified by measured accepted throughput; no overlapping write scopes | Planned — detailed adoption plan linked below |
| C16 | Benchmarking and performance analytics | Golden task suite, baseline/optimized runner, quality scoring, usage aggregation, report/chart data | Repeatable runs compare equivalent tasks and include quality, rework, latency, and sample size | Planned |
| C17 | Operational rollout and continuous optimization | Usage guardrails, alerts, runbooks, rollback, dashboard integration, monthly calibration | Subscription-only mode verified; budget/allowance controls tested; human approvals enforced | Planned |

## Dependencies

- C11 precedes every other phase.
- C12 provides trustworthy usage events for C13–C16.
- C13 depends on Agent Intelligence agent-profile and provider-compatibility contracts (A34/A38).
- C14 depends on the context-package contract (A36) and canonical Brain/Project Brain access boundaries.
- C15 depends on Engineering OS ownership/concurrency contracts (E2/E3) and Hub worker preflight (H0).
- C16 depends on C12–C15 and the Agent Intelligence evaluation workstream (A39).
- C17 depends on C16 and the Hub runtime foundations (H1–H6).

## C11 implementation included in this repository branch

- Provider-neutral usage-event and efficiency-benchmark schemas.
- Synthetic fixtures that contain no private session data.
- Standard-library validator and CI integration.
- Claude-only capability pack with model-routing and context-efficiency policies.
- Installable Claude Ultra efficiency skill.
- Integrated roadmap and architecture references.

Detailed tool evaluation, context-capsule design, parallel/swarm composition and benchmark gates are specified in [Context-Efficient Parallel Agent Execution — Adoption Plan](context-parallel-efficiency-adoption-plan.md). This extends C14/C15 and reuses the existing context, routing, orchestration and benchmark contracts.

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


## Opus 5.5-specific work added to existing phases

The following requirements refine C13–C17; they do not create a second routing, task, scheduler or benchmark subsystem.

| Existing phase | Additional implementation requirement | Acceptance evidence |
|---|---|---|
| C13 — Intelligent Claude model routing | Add model/version-scoped effort capabilities and a task-risk/complexity effort policy. Start Opus 5.5 evaluation at medium, then choose a default from representative golden-task results. | Capability record identifies supported levels and setting scope; effort sweep reports quality, acceptance, latency, usage and rework by task class. |
| C14 — Context and prompt-cache optimization | Record effort-setting scope and test per-message effort changes only where supported. Preserve stable prompt prefixes and distinguish cache invalidation from cache reuse. | Runtime-specific compatibility test documents cache behavior; no unsupported cache-preservation claim. |
| C15 — Agent orchestration and concurrency | Add durable checklist reconciliation, task completion guards, bounded continuation, active-worker checks, cancellation and advisory time-budget signals. | Tests prove text-only end-of-turn/progress updates cannot mark incomplete tasks done; continuation stops at the configured cap; hard timeout is enforced externally. |
| C16 — Benchmarking and performance analytics | Add effort-level comparisons and time-budget experiments to the existing golden-task benchmark protocol. | Comparable task/revision cohorts report quality, acceptance, latency, token/usage dimensions, rework and sample size. |
| C17 — Operational rollout and continuous optimization | Gate optional visual-analysis containers and provider-specific features through compatibility evidence and operator approval. | Image tooling is isolated and optional; no account-reset automation or application dependency is introduced. |

### Explicit exclusions

- Do not create another skill registry, model router, task checklist database, scheduler, telemetry ledger or memory store.
- Do not make Opus 5.5 effort defaults global to other Claude models or providers.
- Do not automate promotional/banked usage resets or scrape account pages.
- Do not install Pillow/OpenCV into every project or add them to application dependency manifests.
- Do not ask for hidden chain-of-thought, and do not treat an earlier answer as immutable when new evidence contradicts it.
- Do not claim a capability is implemented because its documentation or schema exists.


### Additional Opus 5.5 migration and harness requirements

Refine the existing milestones as follows:

| Existing phase | Additional requirement | Acceptance evidence |
|---|---|---|
| C13 — Intelligent Claude model routing | Add Opus 5.5 thinking-mode compatibility and `max_tokens` guidance for direct API integrations, separate from Claude Code subscription routing. | Migration tests reject unsupported disabled/manual thinking settings; API adapters parse block types correctly and do not assume the first block is text. |
| C14 — Context and prompt-cache optimization | Keep progress-update blocks and API thinking blocks intact where a direct Messages API adapter exists; add provenance and untrusted-content handling for connected-app and pasted-source workflows. | API round-trip tests preserve block order/signatures; prompt-injection tests prove pasted/retrieved instructions cannot override policy or tool authorization. |
| C15 — Agent orchestration and concurrency | Add progress-update observability, elapsed/budget signals, and multiapp pre-action discovery under least privilege. | UI distinguishes progress from completion; timeouts/cancellation remain external; tests show agents inspect authorized relevant records without crossing access boundaries. |
| C16 — Benchmarking and performance analytics | Benchmark migration behavior, time-to-first-token, silent progress intervals, effort and time-signal effects. | Reports separate API adapter metrics from Claude Code CLI metrics and include quality/rework evidence. |
| C17 — Operational rollout and continuous optimization | Gate API-only beta features separately from the subscription-only CLI profile. | No API billing fallback; feature compatibility evidence identifies exact runtime, model and beta header. |

Do not treat API-specific response-block handling as an implemented Claude Code CLI feature. The current C11–C17 workstream remains subscription-only unless its scope is explicitly changed and approved.
