# Phase 13 — Subscription Account Entitlement and Capacity Discovery

Status: contract and local decision-engine slice. No live account was queried by this repository PR.

## Why this phase exists

Phase 11 already defines subscription-only model routing and usage telemetry. Phase 12 P6 records Claude Code runtime capability evidence, and P7 defines authoritative usage gates, pause/resume and recovery. Those contracts do not yet answer four account-level questions:

1. Which subscription identities are locally available and authenticated?
2. What premium plan/tier is each account actually entitled to?
3. What current usage window and remaining allowance can the provider authoritatively report?
4. What concurrency is safe for that exact plan, account, and installed runtime?

Phase 13 adds this missing account-entitlement layer. It does not replace the Phase 11 router or Phase 12 usage gate.

## Repository audit and reuse

- **PR #37 / Phase 11 W1–W7:** Claude subscription-only routing, model capability discovery, usage events and efficiency policy. Reuse its usage event and role routing.
- **PR #51:** Claude Ultra efficiency, cache-aware optimization and benchmark goals. Keep those metrics separate from subscription quota.
- **PR #57 / Phase 12 P1–P3:** portable machine profile and credential-safe import/export. Reuse machine profile ownership; do not export authentication.
- **PR #60 / P4:** cross-platform bootstrap. No changes required.
- **PRs #76/#78/#79 / P5:** competing project attachment drafts. Not duplicated.
- **PRs #77/#80 / P6:** competing Claude runtime compatibility evidence drafts. Reuse P6 concurrency evidence; select one canonical branch before merging.
- **PR #81 / P7:** authoritative usage gate and recovery policy. Reuse its fail-closed behavior and preserve the no-automatic-identity-switch rule.
- **PR #27:** optional Claude + Grok subscription workflow. Treat Grok as an independently assigned provider slot, not an automatic Claude fallback.
- **PR #68:** workstream reconciliation. This phase fills the account entitlement/capacity gap rather than adding another model router or usage ledger.

## Supported discovery model

The discovery adapter is read-only and may use only:
- an official provider entitlement/usage source, if the provider exposes one;
- a documented provider CLI status/usage command, if it exposes the required field;
- explicit operator attestation, clearly labelled as non-authoritative.

Do not scrape private account pages, reverse-engineer undocumented endpoints, extract cookies/tokens, or infer plan tier from token totals, API-equivalent cost, model access, account email, or the presence of a CLI login.

A provider CLI login proves only the authentication state it reports. It does not prove the subscription plan or remaining allowance unless that CLI explicitly documents those fields. Unsupported fields remain `unknown`.

## Account snapshot contract

Account identity, authentication and plan are sourced from the P8 provider-neutral entitlement snapshot. P13 capacity evidence contains only runtime probes, explicitly documented provider concurrency limits and operator caps. P7 supplies the per-run authoritative usage gate; P13 does not create a second account/plan/auth or usage source.

- The public fixture uses synthetic aliases and synthetic tier labels only.
- Real account email, provider account ID, OAuth/session material, cookies, API keys, raw account-page HTML and raw usage exports are prohibited.
- Plan tier is provider-defined (`tier_id` plus display label) and catalog-versioned. The schema intentionally does not hard-code a mutable list of commercial plan names.
- A tier is `verified` only when its source is an official entitlement source or a provider CLI with documented entitlement output.
- Operator-entered plan names are useful for display and audit but cannot increase automated capacity.
- Usage must be authoritative and fresh. Token counts and API-equivalent estimates are never subscription allowance.

## Cross-phase source ownership and P8 adapter

The legacy `subscription-account-snapshot` is retained for report compatibility only. New runtime capacity evaluation should use `tools/p8_capacity_adapter.py`:

- P8 snapshot: sole source for account alias, provider, authentication, subscription and plan tier.
- P7 usage-gate decision: sole source for current usage state and pause/continue behavior; it is run-scoped and must be fresh.
- P13 capacity evidence: runtime probe, explicit provider concurrency evidence (if published), operator enablement and operator cap only. It must not duplicate plan, authentication or usage fields.
- Claude plan catalog: verified plan tier selects a workload band (for example Max = balanced); it does not raise concurrency.
- P9 remains the final dispatch gate. A capacity decision always has `dispatch_authorized=false`.

If no official provider concurrency limit is published, the adapter uses the P13 per-account policy ceiling and records `provider_concurrency_limit_not_published_policy_cap_used`. It does not infer concurrency from a premium plan or usage multiplier. A verified provider concurrency limit may only reduce the policy ceiling.

Example synthetic evaluation:

```bash
python3 tools/p8_capacity_adapter.py \
  --p8-snapshot tests/platform/fixtures/p8-account-entitlement-snapshot.synthetic.json \
  --capacity-evidence tests/platform/fixtures/subscription-capacity-evidence.synthetic.json \
  --p7-usage-gate tests/platform/fixtures/p7-usage-gate-decision.synthetic.json
python3 tests/platform/validate_p8_capacity_adapter.py
python3 tests/platform/test_p8_capacity_adapter.py
```

The adapter is currently Claude Code-only because the available P7 usage-gate contract is Claude-scoped. Grok, OpenAI, Cursor and Google require a provider-neutral usage-gate contract before this adapter can evaluate them. It is one-account/run scoped because P7 decisions are run-scoped. A Hub worker must request a fresh P7 decision for each dispatch attempt; do not reuse a previous run's usage gate.

## Provider-neutral Q5 integration

The original `tools/p8_capacity_adapter.py` remains the Claude/P7 compatibility path. The new `tools/provider_usage_capacity_adapter.py` joins P8 + Q5 + P13 without translating Q5 into the Claude-specific P7 schema.

- P8 remains the only account, plan and authentication source.
- Q5 remains the run/task/attempt-scoped usage decision source.
- P13 remains the runtime/concurrency/operator capacity authority.
- The adapter requires an explicitly available and verified P8 `parallel_sessions` capability. A premium plan label alone cannot satisfy this requirement.
- The account's product must match across P8, Q5 and P13. ChatGPT and Codex are separate products even though they share the OpenAI provider.
- The provider source matrix must explicitly mark a source `provider_cli_verified` or `official_api_verified`, and its method/confidence must match the observation. Manual UI attestation stays human-review-only.
- Free, generic-paid, unknown and unverified plan records cannot scale. API-metered, managed-workspace and local billing cannot enter this subscription capacity path.
- Provider concurrency, runtime-tested concurrency, the P8 parallel-session entitlement, operator cap, policy cap and authoritative usage cap are intersected. Plan tier never raises concurrency.
- The result records P8/P13/Q5 evidence IDs and run/task/attempt identifiers. It always sets `dispatch_authorized=false`; P9 remains the dispatch gate.

The checked-in source matrix currently marks all five consumer products `manual_capture_only`. The generic adapter is therefore ready for reviewed provider-source graduation, but it does not claim automatic live usage access for any provider. Its positive-path test uses an in-memory source-matrix promotion only.

Example:

```bash
python3 tools/provider_usage_capacity_adapter.py \
  --p8-snapshot tests/platform/fixtures/provider-capacity-p8.synthetic.json \
  --capacity-evidence tests/platform/fixtures/provider-capacity-p13.synthetic.json \
  --usage-evidence tests/platform/fixtures/provider-capacity-usage.synthetic.json \
  --now 2026-12-02T12:15:00Z
python3 tests/platform/test_provider_usage_capacity_adapter.py
```

## Tier-aware capacity calculation

For each account:

`effective_account_cap = min(account_state_cap, provider_concurrency_cap, runtime_tested_cap, operator_cap, policy_cap, usage_cap)`

Account-state cap is zero when the account is disabled, authentication/subscription is inactive or unverified, or the root snapshot is stale. Runtime cap is zero when the concurrency probe is stale or unverified. Usage caps in the initial policy:
- authoritative available: up to 2;
- near limit: at most 1;
- limit reached: 0 (pause);
- unknown/unavailable/stale/non-authoritative: 0 (human review).

The global scheduler cap is:

`effective_global_cap = min(sum(eligible_account_caps), global_policy_cap)`

Initial rollout starts at one global session and has a hard ceiling of two global sessions and two per account. A higher plan tier alone does not increase concurrency; it selects a workload band only. Growth requires all of the following:
1. verified P8 plan entitlement; a provider concurrency limit only when officially documented, otherwise the policy ceiling;
2. authoritative fresh usage observations;
3. passed runtime concurrency evidence for the proposed level;
4. two consecutive authoritative observations at that level;
5. three successful canary tasks with no quality/regression gate failure;
6. explicit operator approval.

The initial policy therefore permits measured growth from one to two sessions, but never more than the current two-session hard ceiling. Raising that ceiling is a separate reviewed policy change after real account/runtime evidence.

## Account assignment and anti-abuse boundary

- Each run receives an explicit account alias at dispatch.
- Multiple separately paid accounts may be represented as separate slots; aggregate capacity is bounded by the global policy.
- Do not rotate identities after a rate limit, move a blocked task to another account automatically, pool subscription quotas, or use another account to evade a provider limit.
- A task cannot change account/provider mid-run. A new assignment requires a checkpoint and an operator-approved new attempt.
- Grok is an optional separately authorized provider slot from PR #27. It is not a hidden fallback for a Claude subscription limit. Provider-specific terms and runtime capability must be verified independently.

## Decision and dashboard data

The capacity decision records:
- account alias and snapshot reference;
- eligibility and reason codes;
- each independent cap (documented provider concurrency or policy ceiling, tested runtime, operator, policy, usage);
- the computed effective cap;
- previous/next cap and hold/scale-up/scale-down/pause action;
- evidence references and whether operator approval is required.

Dashboard cards should show account aliases, provider, plan label/verification, authentication, subscription state, usage-window state/reset time, last observation age, runtime concurrency evidence, effective capacity, and why capacity is blocked. Do not display account emails, credentials, raw account pages or private usage exports.

## Seven subphases and acceptance gates

| ID | Subphase | Deliverable | State |
|---|---|---|---|
| I1 | Account inventory | Opaque account aliases, provider slots and privacy-safe snapshot | Contract added |
| I2 | Entitlement tier discovery | Provider-defined tier and provenance contract; unknown stays unknown | Contract added |
| I3 | Usage-window reconciliation | Fresh authoritative usage, reset window and near-limit behavior | Contract added |
| I4 | Runtime capacity evidence | Per-account tested concurrency linked to P6 evidence | Contract added |
| I5 | Capacity calculator | Min-cap formula and account/global effective limits | Local decision engine added |
| I6 | Controlled scaling | Canary, two-observation and operator-approval gates | Policy and tests added |
| I7 | Dashboard/CI conformance | Synthetic data, privacy tests, docs and CI workflow | Added; CI pending |

**Phase 13 contract artifacts: 7/7 represented. Runtime account discovery: 0 accounts probed. Runtime scaling evidence: 0/7 verified.** These are distinct measures; a contract fixture is not a live account test.

## Sanitized account report and freshness gates

The decision engine now reports each configured account's opaque alias, provider, exact plan label, verification source, subscription state, authentication state, usage state/confidence, runtime probe state, each independent capacity cap, and the resulting effective capacity. It also reports the aggregate global cap and whether the evidence only supports holding, blocking, or requesting operator review.

Use `--report` to evaluate every account in the local snapshot:

```bash
python3 tools/subscription_account_capacity.py \
  --snapshot ~/.config/ai-dev-kit/accounts/subscriptions.json \
  --policy registry/subscription-account-capacity-policy.example.json \
  --report
```

The legacy report does not authorize scale-up. The P8 adapter is the preferred source-aligned run-time path; its capacity result also does not authorize dispatch. A higher effective cap is labelled `operator_review_required`; the two-observation, three-canary, and explicit-approval gates remain mandatory. Optional `--output` writes a new file outside this repository with mode `0600` and refuses overwrite.

All snapshot, authentication, subscription, plan, usage, and runtime timestamps must be fresh and not future-dated. A future timestamp is not treated as fresh. CLI evaluation uses current UTC time by default; CI supplies an explicit fixture time for deterministic tests.

## Verification and rollout

1. Run the validator and unit tests against synthetic fixtures.
2. On the operator's machine, enumerate configured Claude/Grok CLI slots without printing account identifiers or secrets.
3. Verify authentication status independently for each alias.
4. Query only documented entitlement and usage surfaces; preserve unknown fields.
5. Record a local-private snapshot with timestamp and source provenance.
6. Run concurrency probes in disposable worktrees, starting at one session.
7. Run three canary tasks; compare successful-task quality, duration, retries and resource use.
8. Request operator approval before raising the effective cap from one to two.
9. Keep P7's pause/review behavior when usage is unknown or a limit is reached.

## Non-goals

- No live provider account login or account switching in this public repository.
- No private account data, credentials, cookies, raw usage export or personal identifiers.
- No API billing, API-key fallback, quota pooling, subscription-token extraction or automatic rate-limit failover.
- No production AI Coding Hub scheduler or dashboard implementation; those remain runtime responsibilities.
- No assumption that a provider's premium tier guarantees a specific number of parallel sessions.

## Q5 follow-up — provider-neutral usage gate

The P8/P7 capacity adapter is currently Claude Code-only because the P7 usage decision schema is Claude-scoped. The follow-up contract for additional provider products is documented in [provider-neutral usage gate](provider-neutral-usage-gate.md). It normalizes source, confidence, freshness and native usage windows without inventing consumer APIs or comparing provider quota units.

The contract keeps plan tier separate from usage availability: a premium tier can select a workload band, but it cannot make an unknown quota available or raise concurrency. Manual UI observations remain non-authoritative; unknown/stale evidence requires human review. The Grok/Cursor shared X Subscription pool is represented by one opaque reference and is never aggregated or transferred.

Phase 13 remains six canonical work packages (Q1–Q6), with 0/6 accepted complete. This Q5 follow-up adds one offline artifact set; live account verification, supported provider usage adapters and live capacity verification remain 0.
