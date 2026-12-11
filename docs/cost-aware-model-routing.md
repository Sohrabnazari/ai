# Cost-aware model routing and orchestration policy

Status: provider-neutral policy contract for the AI Coding Hub. This document does not implement a live router or claim that every model/transport is available to every account.

## Objective

Minimize **cost per successfully completed, independently verified engineering task** while preserving correctness, security, and review quality. Token price alone is not the optimization target.

The system separates agent roles from provider/model identities. A role declares capabilities and permissions; a routing policy resolves that role to a provider, model, transport, and budget for each immutable run attempt.

## Non-negotiable operating rules

1. Claude Opus remains the advisor for initial planning, milestone decisions, and final review. It is not called for every worker turn.
2. Start with one implementer and at most two genuinely independent parallel workers. Increase concurrency only when measured throughput justifies the extra spend.
3. Each worker receives a bounded task contract, acceptance criteria, owner_files, allowed tools, a dedicated branch/worktree, timeout, and hard budget.
4. Do not run parallel writers against overlapping paths, shared manifests, lockfiles, or generated outputs.
5. The builder cannot approve its own work or mark a task complete. Review and verification use independent read-only contexts.
6. Permit at most two correction attempts for a worker result and one model-escalation step by default. Further retries require an explicit policy/approval decision.
7. Stop on budget exhaustion, repeated tool failure, permission denial, or scope expansion. Never silently switch to a more expensive model.
8. Preserve provider-specific execution modes. API billing, CLI subscription/OAuth execution, and local inference are distinct transports and must not be treated as interchangeable.
9. Never place API keys, provider credentials, private Brain content, or customer data in task prompts, fixtures, logs, or this public repository.
10. Record the resolved provider/model/version and actual transport for every run and every attributable usage event.

## Initial routing profile

These are starting defaults for evaluation, not claims that one model is universally best.

| Role / task | Default route | Escalation | Notes |
|---|---|---|---|
| Advisor / architecture / task plan | Claude Opus 5.5 | Human decision; optionally a second independent frontier review | Opus is invoked at plan and review gates, not on every worker iteration |
| Small exploration, extraction, summaries, test-case drafts | Claude Haiku 5.5 or GPT-6 Luna | GPT-6.1 Terra | Keep context narrow; do not send the whole repository by default |
| Routine implementation / bounded refactor / API wiring | GPT-6 Luna | GPT-6.1 Terra or Claude Sonnet 5.5 | Default implementation worker candidate; evaluate on the user's real task corpus |
| Complex debugging / cross-module implementation | GPT-6.1 Terra | Claude Sonnet 5.5 or Grok 4.7 | Escalate only with evidence of complexity or a failed lower-cost attempt |
| Alternative implementation / independent second opinion | Grok 4.3 | Grok 4.7 | Use as a targeted challenger, not a duplicate implementation worker |
| Final PR review / security-sensitive reasoning | Claude Opus 5.5 | Human review | Read-only review of the actual diff, test evidence, and acceptance criteria |
| Local-model experiment | Qwen 3.8-27B API candidate | Hosted route selected by policy | Price, endpoint, quality, regional availability, and data terms must be verified before activation |

GPT-6 Luna and Terra are API model identifiers, not ChatGPT subscription entitlements. API usage is billed separately. Likewise, a Claude Code subscription session is not equivalent to Anthropic API usage. The router must store the actual transport and billing source.

## Model price snapshot

Reference rates below are USD per million tokens (MTok), standard text API rates observed on 2026-12-11. They are configuration inputs, not a promise of final invoice cost. Context length, processing tier, regional endpoint, cache writes/reads, tools, and provider changes can alter the effective rate.

| Model | Input / MTok | Output / MTok | Cached input / MTok | Pricing condition |
|---|---:|---:|---:|---|
| GPT-6 Luna | $0.05 | $0.25 | $0.005 | Standard listed rate |
| GPT-6.1 Terra | $0.50 | $2.50 | $0.025 | Standard listed rate |
| Claude Haiku 5.5 | $0.10 | $0.50 | $0.01 (up to 100K); $0.05 (over 100K) | Prompts up to 100K; over 100K input is $0.50 and output is $2.50 |
| Claude Sonnet 5.5 | $2.00 | $10.00 | $0.10 | Standard listed rate |
| Claude Opus 5.5 | $4.00 | $20.00 | $0.20 | Standard listed rate |
| Claude Fable 5.2 | $8.00 | $40.00 | $0.20 | Long-horizon reasoning; verify API model availability before enabling |
| Grok 4.3 | $1.25 | $2.50 | $0.20 | Short context; >=200K context has higher rates |
| Grok 4.7 | $2.00 | $6.00 | $0.50 | Short context; >=200K context has higher rates |
| Qwen 3.8-27B | Not verified | Not verified | Not verified | Candidate only; obtain a provider-specific quote and validate the exact model ID |

Official pricing references:
- OpenAI: https://developers.openai.com/api/docs/pricing
- Anthropic: https://claude.com/pricing and https://platform.claude.com/docs/en/about-claude/pricing
- xAI: https://docs.x.ai/developers/pricing

Pricing records must be versioned with effective_at, captured_at, source_url, currency, context band, processing tier, cache rates, and a content hash. Do not bake prices into application code or infer actual spend from a stale price table.

## Escalation policy

Escalate only when one or more observable conditions hold:

- A required acceptance criterion remains unmet after a bounded attempt.
- The worker reports a concrete blocker with file/test evidence.
- The task crosses a complexity boundary declared in its plan (for example, cross-package API changes or an unresolved architectural trade-off).
- A verifier reports a reproducible failure that the current worker cannot explain.
- An independent reviewer finds a high-confidence correctness or security issue.

Before escalation, compact the context: task contract, relevant files, minimal diff, failing command/output, attempted fix, and remaining question. Do not forward the full conversation or all repository files by default.

Escalation creates a new immutable run attempt with a parent_run_id, reason, selected route, and separate budget. The prior attempt and its usage remain in the ledger.

## Budget policy

Initial proposed $200/month API budget envelope (a cap proposal, not a forecast):

| Envelope | Monthly allocation |
|---|---:|
| Routine worker models | $70 |
| Advisor / Opus planning and review | $75 |
| Escalations and independent second opinions | $25 |
| Unallocated safety buffer | $30 |
| **Total** | **$200** |

Enforce limits at user, project, task, run, and model levels. Reserve budget before dispatch; reconcile against actual provider usage afterward. Stop before exceeding the hard limit. Any increase requires approval bound to the revised budget.

The supplied usage snapshot shows the most recent four reported weeks cost $1,016.16 (about $1,100 per four weeks at the observed pace). Therefore, the proposed $200/month envelope requires a substantial reduction in usage or a different billing arrangement; it must not be presented as a forecast of current spend.

## Routing decision sequence

1. Validate task scope, sensitivity, transport permissions, and acceptance criteria.
2. Estimate task class, required capabilities, context size, and risk.
3. Filter out providers/models that fail availability, policy, credential, region, or capability constraints.
4. Select the lowest-cost eligible route that meets the task's measured quality threshold.
5. Reserve task/run budget and record the routing decision and pricing snapshot.
6. Execute with bounded context, tools, turns, concurrency, and timeout.
7. Verify independently; escalate only under the conditions above.
8. Reconcile actual token usage, provider invoice usage where available, cost, latency, retries, and task outcome.
9. Update routing decisions only from evaluation evidence, not a single anecdotal success.

## Evaluation metrics

Primary metric:
- Cost per successfully completed task = total attributable cost of all attempts / number of tasks that pass required acceptance, verification, and review gates.

Also record:
- Acceptance-criterion pass rate and regression rate.
- Human correction/rework time.
- First-pass success and escalation rate.
- Input, output, cache-read, and cache-write tokens.
- Actual billed cost, estimated cost, and reconciliation delta.
- End-to-end latency, model latency, queue time, and retry count.
- Tool errors, timeout rate, and cancellation rate.
- Cost by project, task class, role, provider, model, and transport.

A cheap model that causes repeated retries or human rework is not a cost optimization.

## Runtime boundary

This repository defines policy, schemas, fixtures, and reusable instructions only. The live router, provider credentials, durable usage ledger, scheduler, and operator dashboard belong in the separate AI Coding Hub runtime. The runtime must consume a pinned version of these contracts and must not create a competing task ledger.
