# R3 extension — account entitlement discovery and premium-aware routing

**Status:** contract and reference-policy proposal.  
**Parent workstream:** Phase 11 provider routing, R3 (subscription-aware authentication, usage, and budgets).  
**Repository boundary:** this repository defines the portable contract and validation. Live account discovery, credential handling, usage polling, and route execution belong in the separate AI Coding Hub runtime.

## Problem and existing-work audit

The existing drafts already cover most of the surrounding system:

- PR #50 owns provider adapters, model routing, eligibility gates, subscription/API separation, and cross-provider handoff.
- PR #37 owns the Claude-native subscription policy and runtime model discovery.
- PR #43 explicitly says account aliases are configuration identifiers, forbids quota-evasion account rotation, and separates subscription quota from API charges and API-equivalent estimates.
- PR #26 owns usage/cost accounting and budget reservations.
- PR #27 is an optional Claude + Grok profile; it is not the default provider policy.
- PR #81 adds a Claude usage gate: unknown/unavailable usage requires human review, and exhausted allowance pauses. It explicitly disables subscription identity switching.
- PR #68 reconciles these overlapping workstreams and says to extend the shared contracts rather than create another router or ledger.

The missing contract is a **credential-free, provider-neutral account entitlement snapshot**: which explicitly configured account is available, what plan/tier has actually been verified, which models/features that account currently exposes, what authoritative usage windows say, and which projects/tasks the operator authorized it for.

## Required behavior

1. Discover only accounts configured by the operator, using supported provider CLI/API surfaces or an explicit user confirmation.
2. Store only a user-defined opaque alias such as `claude-primary`. Never store emails, provider account IDs, cookies, OAuth tokens, API keys, browser profiles, or raw session material.
3. Verify authentication, account availability, plan label/tier, model list, feature entitlements, and usage windows independently. A successful CLI launch does not prove all of these.
4. Keep provider plan label and normalized tier separate. Normalized tiers are `free`, `standard`, `paid`, `premium`, `enterprise`, and `unknown`; the mapping is provider-specific and must be confirmed by an authoritative source or the operator.
5. A plan tier is **not** proof of a model, context size, feature, concurrency allowance, or remaining quota. Discover capabilities and usage separately.
6. Use a fresh, authenticated, explicitly selected account for a new run only when provider, model, task capabilities, project scope, budget, and usage gates pass.
7. Prefer a higher tier only after hard eligibility and measured quality/usage checks. Compare tier labels only within the same provider; do not assume that one vendor's Premium is equivalent to another vendor's Pro/Max/Enterprise.
8. If auth, tier, availability, or required usage is unknown/stale, fail closed to `needs_human` or queue; never coerce unknown to zero or available.
9. If an authoritative usage source reports a limit, pause the run. Do not automatically rotate to another identity on the same provider to evade a limit. Account selection for a new run is a separate, operator-approved configuration action.
10. A provider with a higher tier remains ineligible if disabled, unauthenticated, unhealthy, out of quota, missing required models/features, outside project scope, or not approved for the task.

## Account selection sequence

~~~mermaid
flowchart TD
  A[Enumerate operator-configured account aliases] --> B[Check provider enabled and account authorized]
  B --> C[Verify auth and snapshot freshness]
  C --> D[Read provider plan and normalized tier evidence]
  D --> E[Discover actual models and feature entitlements]
  E --> F[Read authoritative usage windows where required]
  F --> G{All hard eligibility gates pass?}
  G -- No --> H[Pause, queue, or request human review]
  G -- Yes --> I[Rank by task quality and capability fit]
  I --> J[Compare quota headroom and plan tier within provider]
  J --> K[Use operator-selected identity for this new run]
  K --> L[Record immutable decision and evidence references]
  M[Limit reached] --> N[Pause; no account rotation]
~~~

## Tier-aware ranking

Plan tier is a bounded preference, not the primary eligibility test. Recommended order:

1. Operator authorization and provider enablement.
2. Fresh authentication and live account availability.
3. Exact model and required feature capability.
4. Authoritative usage headroom and policy budget.
5. Verified success/quality for the task class.
6. Higher verified tier **within the same provider**, only when earlier signals are equivalent.
7. Latency, health, cost, and explicit user preference.

A "premium" label never overrides missing capability, invalid auth, exhausted quota, or project-policy denial. Do not route every task to the most expensive tier: use the least powerful eligible tier that meets the task's requirements, unless the operator explicitly prefers otherwise.

## Snapshot freshness and unknown values

The example policy uses a configurable 15-minute maximum age. The runtime should refresh before dispatch and invalidate snapshots after authentication changes, provider errors, model-list changes, usage warnings, or plan changes.

- Unknown is not zero.
- Missing quota telemetry is not unlimited.
- Session token counts are not account allowance.
- API-equivalent cost is not subscription spend or quota.
- User-entered plan labels are marked `user_confirmed`, not provider-authoritative.
- Stale data cannot authorize a premium-tier or quota-sensitive route.

## Security and terms boundary

- No browser-cookie scraping, token extraction, undocumented private endpoint, account sharing, or impersonation.
- No quota circumvention or automatic same-provider identity rotation.
- No public-repository storage of real account details.
- Account aliases and authorization stay in local-private runtime configuration.
- Provider-specific plan/tier mappings must cite current official documentation or a user-confirmed account view; this repository does not hard-code vendor prices or benefits.

## Phase 11 R3 subphases

| Subphase | Deliverable | State |
|---|---|---|
| R3.1 | Account entitlement snapshot schema | Contract added in this PR |
| R3.2 | Account discovery and tier/feature evidence policy | Contract added in this PR |
| R3.3 | Safe account-selection and no-rotation rules | Policy and validator added in this PR |
| R3.4 | Provider-specific entitlement mapping and adapter conformance | Planned; requires live Hub adapters and current provider evidence |
| R3.5 | Runtime refresh, routing integration, and operator account view | Planned in AI Coding Hub runtime |
| R3.6 | Live account smoke tests and benchmark of entitlement-aware routing | Planned; requires user-authorized account access |

**R3 extension: 3/6 contract subphases delivered (50%).** Runtime/adapter verification: 0/3. The three delivered subphases are artifacts in a draft PR, not merged or deployed functionality.

~~~mermaid
xychart-beta
  title "R3 account-entitlement delivery"
  x-axis ["Contract delivered", "Runtime/evidence pending"]
  y-axis "Subphases" 0 --> 3
  bar [3, 3]
~~~

## Validation

Run:

```bash
python3 tests/platform/validate_account_entitlements.py
```

The validator checks the Draft 2020-12 schema declaration, provider policy, synthetic snapshots, account alias privacy, tier evidence, one selected identity per provider, authoritative quota semantics, and fail-closed rules. It does not connect to any provider account.

## Sources and dependencies

- [PR #50 — provider routing and handoff](https://github.com/Sohrabnazari/ai/pull/50)
- [PR #37 — Claude subscription policy](https://github.com/Sohrabnazari/ai/pull/37)
- [PR #43 — routing observability and account-alias rules](https://github.com/Sohrabnazari/ai/pull/43)
- [PR #26 — usage and cost ledger](https://github.com/Sohrabnazari/ai/pull/26)
- [PR #27 — optional Claude + Grok profile](https://github.com/Sohrabnazari/ai/pull/27)
- [PR #68 — Phase 11 workstream reconciliation](https://github.com/Sohrabnazari/ai/pull/68)
- [PR #81 — authoritative usage gate and recovery](https://github.com/Sohrabnazari/ai/pull/81)
