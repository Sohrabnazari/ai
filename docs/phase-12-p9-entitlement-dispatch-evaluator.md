# Phase 12 P9 — Request-level account entitlement decision

## Purpose

P9 adds a deterministic decision for one requested Claude Code model, using the private account snapshot produced by P8. It answers whether the account's current evidence supports the requested model and workload window.

P9 does **not** dispatch work, start sessions, assign accounts, or set concurrency. Its `eligible` result means only that the account/model entitlement gate passed. Final dispatch still requires the P7 usage/recovery gate and the Phase 13 subscription-account capacity decision.

## Existing work reused

- P8 / PR #93 owns account identity boundaries, plan evidence, authentication, subscription state, and observed model aliases.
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

Unknown, stale, estimated, future-dated, or unsupported evidence fails closed. A plan tier never implies access to a model alias. A requested model not present in the latest /model observation is blocked.

## Agent-role model requirements

The canonical P9 policy defines two strict role mappings:

| Agent role | Required model alias | Mismatch behavior |
|---|---|---|
| advisor | opus | Block; no downgrade |
| worker | haiku | Block; no downgrade |

The role constraint is checked in addition to current account and model evidence. If Opus is not listed by /model for the selected account, an advisor request is blocked rather than silently changed to Sonnet. The same rule applies to a worker request without Haiku. Omitting --role keeps the generic request path.


Fable has a separate weekly allowance. The current P8 snapshot does not contain a separate Fable usage observation, so the evaluator requests human review rather than reusing general Claude Code usage.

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

The tool prints a machine-readable decision and exits 0 only for `eligible`; it never starts a Claude Code session or calls a provider API. The output includes the requested role and still requires the separate Phase 13 capacity decision. The decision includes the requested role and continues to require the separate Phase 13 capacity decision.

## P9 progress

| Subphase | Deliverable | State |
|---|---|---|
| 1 | Request-level decision schema and evaluator | Added in this branch |
| 2 | Authentication/plan/usage/model freshness gates | Added in this branch |
| 3 | Synthetic regression tests for tier/model/usage decisions | Added in this branch |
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
