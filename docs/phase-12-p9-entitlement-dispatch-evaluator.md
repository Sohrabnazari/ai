# Phase 12 P9 — Request-level account entitlement decision

## Purpose

P9 adds a deterministic decision for one requested Claude Code model, using the private account snapshot produced by P8. It answers whether the account's current evidence supports the requested model and workload window.

P9 does **not** dispatch work, start sessions, assign accounts, or set concurrency. Its `eligible` result means only that the account/model entitlement gate passed. Final dispatch still requires the P7 usage/recovery gate and the Phase 13 subscription-account capacity decision.

## Existing work reused

- P8 / PR #93 owns account identity boundaries, plan evidence, authentication, subscription state, observed model aliases, and private feature-specific usage evidence.
- P7 / PR #81 remains authoritative for usage limits, pause/resume, and recovery.
- Phase 11 / PR #50 owns provider routing and billing separation.
- Phase 13 / PR #105 owns capacity calculation, runtime-tested caps, explicit account assignment, and controlled scale-up.
- Phase 13 U6 / PR #107 owns local provider CLI discovery and operator-attested plan capture.
- Phase 13 U4 / PR #110 documents provider account/usage sources. No supported public consumer-account plan/quota APIs were documented in the reviewed sources.
- P8 reconciliation / PR #109 identified the existing P9 evaluator branch as divergent. This branch ports only the unique evaluator/schema/tests onto the current P8 head instead of merging the stale 14-commit branch history.

## Decision inputs and freshness

The evaluator reads one private P8 Claude snapshot and requires:

| Signal | Requirement |
|---|---|
| Subscription | Active or trial; API/usage-billed modes are not subscription fallback |
| Authentication | Verified within 60 minutes |
| Plan evidence | Verified within 168 hours (7 days) |
| Usage | Authoritative, available, and observed within 15 minutes |
| Model availability | Exact alias observed from Claude Code /model within 24 hours |
| Team plan | Team administrator evidence |
| Enterprise seat / usage-based / API PAYG | Separately billed; blocked from subscription-only dispatch |
| Ultra long-running window | Explicit Ultra verification; otherwise retain five-hour + weekly window |
| Fable 5.2 usage | Separate authoritative Fable-specific observation from Settings > Usage / `/usage`, fresh within 15 minutes; never reuse general Claude usage |

Unknown, stale, estimated, future-dated, or unsupported evidence fails closed. A plan tier never implies access to a model alias. A requested model not present in the latest /model observation is blocked.

## Agent-role model requirements

The canonical P9 policy defines two strict role mappings:

| Agent role | Required model alias | Mismatch behavior |
|---|---|---|
| advisor | opus | Block; no downgrade |
| worker | haiku | Block; no downgrade |

The role constraint is checked in addition to current account and model evidence. If Opus is not listed by /model for the selected account, an advisor request is blocked rather than silently changed to Sonnet. The same rule applies to a worker request without Haiku. Omitting --role keeps the generic request path.


Fable 5.2 requires Claude Code v2.1.321 or later and the exact runtime alias `claude-fable-5-2`; the legacy generic `fable` alias is not accepted as proof of Fable 5.2 availability. P8 snapshots now carry a separate `feature_usage_evidence.fable` record with state, source, confidence, capture mode, billing mode, timestamp, and explicit usage-credit controls. P9 requires this evidence to be authoritative and no older than 15 minutes. A missing, stale, manually asserted, near-limit, or exhausted Fable allowance cannot be inferred from ordinary Claude `/usage`.

## Fable 5.2 tier-specific allowance policy

| Verified plan tier | Fable allowance path after the supplied promotion window | P9 requirement |
|---|---|---|
| Pro | Usage credits only after 2026-11-16 | Exact alias + separate Fable usage + credits enabled + explicit spend approval |
| Team Standard | Usage credits only after 2026-11-16 | Team-admin plan evidence + exact alias + separate Fable usage + credits enabled + explicit spend approval |
| Max | Separate weekly Fable limit | Exact alias + authoritative Fable-specific weekly allowance state |
| Ultra | Separate weekly Fable limit | Exact alias + authoritative Fable-specific weekly allowance state; Ultra verification remains a separate long-running-window check |
| Team Premium | Separate weekly Fable limit, subject to organization evidence | Team-admin plan evidence + exact alias + authoritative Fable-specific weekly allowance state |

The release notes describe a one-time Fable reset for qualifying paid subscribers from before November 9, 2026 at 10:00 PT. Pro and Team Standard reset windows ended November 16, 2026; Max, Ultra, and Team Premium reset windows end no later than March 8, 2027. P9 does not infer reset eligibility from the plan name or add a reset to the baseline allowance. It evaluates only the current Fable allowance visible in the selected account's Usage UI; any reset already applied must be reflected in that authoritative observation.

For Pro/Team Standard, enabling usage credits is not sufficient by itself: the account snapshot must also record explicit approval for the extra-credit spend. P9 remains subscription-only and never falls back to API billing or another provider.

## Capacity and dispatch boundary

The decision output deliberately contains no concurrency value and never authorizes dispatch. It includes:

- `decision_scope: account_model_entitlement_only`
- `capacity_check_required: true`
- `capacity_authority: phase13_subscription_account_capacity`
- `dispatch_authorized: false`

This prevents a Max/Ultra plan label from bypassing Phase 13's minimum-of-caps calculation. The Phase 13 capacity engine remains responsible for provider-tier limits, runtime-tested concurrency, operator limits, policy limits, usage limits, canary evidence, and explicit approval. P9 cannot authorize a dispatch by itself. Its decision must be combined with the Phase 13 capacity decision before any scheduler action.

P9 also preserves subscription-only execution: API fallback and external-provider fallback remain false; quota pooling and account rotation remain prohibited by the owning policies.

## Run locally

Create and verify a private P8 snapshot first, using the P8 local helper. Then evaluate the exact model alias:

```bash
python3 tools/account_entitlement_decision.py \
  --snapshot "$HOME/.config/ai-dev-kit/accounts/claude-primary.json" \
  --model opus \
  --role advisor
```

The tool prints a machine-readable decision and exits 0 only for `eligible`; it never starts a Claude Code session or calls a provider API. The output includes the requested role and still requires the separate Phase 13 capacity decision.

For Fable 5.2, use the exact release alias and provide a snapshot with a fresh `feature_usage_evidence.fable` record:

```bash
python3 tools/account_entitlement_decision.py \
  --snapshot "$HOME/.config/ai-dev-kit/accounts/claude-primary.json" \
  --model claude-fable-5-2
```

The Fable record must distinguish `included_weekly_limit` from `usage_credits`; Pro/Team Standard credits require both an enabled flag and explicit spend approval.

## P9 progress

| Subphase | Deliverable | State |
|---|---|---|
| 1 | Request-level decision schema and evaluator | Added in this branch |
| 2 | Authentication/plan/usage/model/Fable-feature freshness gates | Added in this branch |
| 3 | Synthetic regression tests for tier/model/usage/Fable billing decisions | Added in this branch |
| 4 | CI compile, schema, and regression validation | Added in this branch; Actions result pending |
| 5 | Documentation and Phase 12 roadmap registration | Added in this branch |
| 6 | AI Hub runtime integration with P7 and Phase 13 capacity | Planned; separate runtime work |

**P9 artifact coverage: 5/6 (83.3%), including the advisor/worker model constraints ported from PR #125 without its fixed concurrency override. Accepted-complete: 0/6. Runtime integration: 0/1.**

```mermaid
xychart-beta
  title "P9 artifact coverage"
  x-axis ["Evaluator", "Freshness", "Tests", "CI", "Docs", "Hub runtime"]
  y-axis "Subphases" 0 --> 1
  bar [1, 1, 1, 1, 1, 0]
```

## Phase 12 overall

Phase 12 now contains **9 milestones (P1–P9)**. All 9 remain in progress pending review and runtime evidence; **0/9 are accepted complete**. This is a milestone-state count, not an effort-weighted completion percentage.

```mermaid
xychart-beta
  title "Phase 12 milestone state"
  x-axis ["In progress", "Accepted complete"]
  y-axis "Milestones" 0 --> 9
  bar [9, 0]
```

No live account was inspected, no provider API was called, and no private account snapshot is included in this repository.
