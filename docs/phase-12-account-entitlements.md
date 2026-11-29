# Phase 12 P8/P9 — account entitlements and tier-aware dispatch

## Purpose and boundary

P8 defines privacy-safe account and plan evidence. P9 adds a deterministic local decision evaluator that applies that evidence before a Claude subscription task can be considered eligible.

This repository contains schemas, policy, fixtures, validators, and a local evaluator. It does not contain the live AI Coding Hub account collector, credential store, scheduler, or provider runtime. Those remain in the separate AI Coding Hub runtime.

## What the evaluator uses

- The explicitly supplied local JSON snapshot; it never searches for accounts.
- The plan facts in registry/claude-plan-entitlements.json.
- The freshness and fail-closed rules in registry/account-entitlement-routing-policy.json.
- The exact model alias observed from Claude Code's /model command.
- Authoritative usage evidence from Claude Code /usage, Settings > Usage, or an approved team-admin source.

The evaluator does not inspect environment variables, OAuth/session files, browser profiles, credentials, or provider APIs. It does not dispatch a task, rotate accounts, change subscriptions, or incur spend.

## Plan tier is not model access

| Claude plan tier | Published baseline | Evaluator behavior |
|---|---|---|
| Free | Claude Code not included | Block subscription dispatch |
| Pro | 1x Pro baseline; five-hour and weekly windows | Bounded workload; exact model still requires runtime evidence |
| Max | 5x Pro baseline; five-hour and weekly windows | Balanced workload; exact model still requires runtime evidence |
| Ultra | 10x Pro baseline | Sustained workload only with verified Ultra behavior; otherwise retain five-hour and weekly window |
| Team Standard / Premium | Organization-managed | Require verified plan, authentication, usage, and model evidence |
| Enterprise seat | Organization-defined | Require verified organization and runtime evidence |
| Enterprise usage-based / API PAYG | Consumption or API billing | Not eligible for the subscription-only route |
| Unknown | Unknown | Human review; never infer a paid tier |

These are published plan facts, not a promise of remaining allowance, concurrency, or access to a specific model. The actual model list must come from the installed runtime. A plan name never authorizes Opus, Fable, or any other alias by itself.

## Decision states

- eligible: verified subscription auth, active plan evidence, fresh model observation containing the requested alias, and fresh authoritative available usage.
- needs_human: missing, stale, estimated, or unknown evidence; near-limit usage; ambiguous billing; or a feature entitlement that needs confirmation.
- paused: authoritative usage reports the limit has been reached.
- blocked: unsupported provider/auth mode, non-subscription billing, a plan that excludes Claude Code, API-key environment ambiguity, or a requested model absent from runtime evidence.

No state automatically changes accounts, pools quotas, switches subscription identity, upgrades a plan, or falls back to API billing or another provider. Maximum concurrency remains the conservative policy value of two; a premium tier does not raise it.

## Local usage

Keep the snapshot outside the repository with owner-only permissions. Do not commit real snapshots or paste credentials into the command line.

~~~bash
python3 tools/account_entitlement_decision.py --snapshot ~/.local/share/ai-dev-kit/private/claude-entitlement.json --model sonnet
python3 tests/machine/test_account_entitlement_decision.py
~~~

For deterministic fixture evaluation, pass an explicit timezone-aware --now value. The evaluator emits a privacy-safe decision record; it does not execute work.

## Evidence freshness

The current policy requires authentication evidence no older than 60 minutes, plan evidence no older than 7 days, model capability evidence no older than 24 hours, and authoritative usage evidence no older than 15 minutes. Stale or missing evidence returns needs_human. Estimated token totals and API-equivalent cost are never treated as subscription allowance.

## Phase 12 milestone status

| Milestone | Scope | State |
|---|---|---|
| P1 | Machine profile contract | In progress |
| P2 | Machine detection and doctor | In progress |
| P3 | Credential-safe profile export/import | In progress |
| P4 | Cross-platform bootstrap | In progress |
| P5 | Safe project attachment/config projection | In progress; competing drafts require consolidation |
| P6 | Claude runtime compatibility evidence | In progress; live host evidence pending |
| P7 | Usage-aware pause/resume and recovery | In progress; runtime recovery pending |
| P8 | Account entitlement and premium-tier discovery | Contract/policy/fixtures staged; live discovery pending |
| P9 | Tier-aware entitlement decision evaluator | Evaluator/schema/tests/CI staged; Hub integration pending |

Phase 12 now contains **9 milestones**. **0/9 are accepted complete**; all remain in progress pending review and runtime evidence.

### P8 progress

- 3/6 contract sub-phases have staged artifacts (50% staged).
- Live account discovery and local-private inventory: 0/2 runtime sub-phases.
- No account credentials or real account snapshots are included.

### P9 progress

- 5/6 sub-phases have artifacts in this branch (83.3% staged).
- Runtime account collection and dispatch integration: 0/1.
- The evaluator is deterministic and local-only; it is not a live provider integration.

~~~mermaid
xychart-beta
  title "Phase 12 milestone state"
  x-axis ["In progress", "Accepted complete"]
  y-axis "Milestones" 0 --> 9
  bar [9, 0]
~~~

~~~mermaid
xychart-beta
  title "P9 delivery evidence"
  x-axis ["Evaluator", "Freshness gate", "Regression tests", "CI", "Documentation", "Hub runtime"]
  y-axis "Sub-phases" 0 --> 1
  bar [1, 1, 1, 1, 1, 0]
~~~

The charts count milestones/sub-phases, not effort-weighted progress. CI success and real provider evidence must be reported separately.
