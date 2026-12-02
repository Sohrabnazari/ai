# Phase 10 — account-aware growth planning

## Purpose

Choose the best growth experiments from social-platform accounts the user already has, using verified connection state, platform plan tier, actual entitlements, API/tool permissions, and audience/content fit.

This R10 workstream is specifically about social channels (LinkedIn, X, GitHub, blog, and other publishing/community platforms). It is not the AI coding-provider subscription inventory. That separate Phase 11/12 workstream is represented by provider-account entitlement PRs #91, #93, #97, #98, #100, and #101; PR #92 was closed as a duplicate. Keep social account data and AI-provider subscription data in separate registries and ownership boundaries. The planner is read-only and offline. It does not connect accounts, publish, schedule, message, follow, buy subscriptions, or change profiles.

## Important distinction: plan vs entitlement vs access

Each account records three separate facts:

1. **Subscription tier** — the exact plan label shown by the platform (or Unknown), its broad class, and the evidence/time used to verify it.
2. **Plan entitlements** — specific paid/free features actually shown as available or unavailable on that account. A tier name alone never proves a feature is enabled.
3. **Operational access** — what an authorized integration or user-assisted workflow can actually read or do (profile, analytics, draft, publish, schedule, community actions). A paid plan does not grant API scopes, and API scopes do not imply a paid feature.

Store only opaque account references. Handles, account IDs, OAuth tokens, passwords, cookies, screenshots, billing records, and analytics exports stay in private storage. The public repository contains only synthetic fixtures.

## Growth selection model

The deterministic planner ranks channels by explicit fit inputs:

| Dimension | Weight |
|---|---:|
| Objective fit | 30% |
| Audience fit | 25% |
| Content fit | 20% |
| Measurement readiness | 15% |
| Effort fit | 10% |

The plan tier is deliberately **not** a direct score factor. A paid tier matters only when a specific required entitlement is verified on the account. Unknown or unverified features are treated as unavailable for planning purposes. The planner does not suggest buying a higher tier; it recommends using existing access, a manual workflow, verifying a claim, or excluding a blocked account.

Eligibility:
- **eligible** — connected and all required capabilities/entitlements are verified available.
- **conditional** — required access or entitlement evidence is unknown/unverified, or fit inputs are incomplete.
- **manual_workflow** — the account is available only through user-assisted access, or a required capability is denied/unavailable.
- **blocked** — account is not connected or its connection state is unknown.

The ranking is a prioritization aid, not a prediction of follower growth or a platform algorithm guarantee. Start with one small experiment per eligible channel and compare platform-native metrics over equivalent reporting windows. Do not compare raw impressions/views across different platforms as if they were equivalent.

## Workflow

1. Inventory only accounts the user explicitly identifies or authorizes.
2. Verify the plan label in the account billing/settings UI; record source and verification time.
3. Verify each relevant entitlement in the account UI or official platform documentation. Never infer features from a plan name alone.
4. Separately verify API scopes, account eligibility, and publisher/analytics adapter support.
5. Enter fit ratings with rationale in the private inventory; leave unknown dimensions blank rather than guessing.
6. Run the offline planner with only the capabilities/entitlements required for the chosen objective.
7. Review the ranked channels, choose one low-risk experiment, and define baseline, target, time window, and stop condition.
8. Keep publishing and all other external writes behind the existing exact-payload human approval contract.

## Reproduce with synthetic data

```bash
python3 tests/platform/validate_personal_visibility.py
python3 -m unittest tests/platform/test_personal_visibility_growth.py
python3 tools/personal_visibility_growth.py tests/platform/fixtures/social-account-inventory.synthetic.json --require-capability profile_read --require-capability analytics_read --require-entitlement advanced_audience_insights
```

The fixture is explicitly synthetic and is not a representation of the user's accounts or subscriptions. Real-account R8 remains blocked until account scope and read-only data access are separately authorized.


## Local-private account capture and tier report

The R10.1 utility turns the schema into an operator-guided local workflow. It does not log in to social platforms or inspect browser sessions. The account owner checks each platform's own Billing/Plan and permission screens, then records normalized facts only.

Create the first private inventory:

```bash
python3 tools/personal_visibility_accounts.py capture \
  --output "$HOME/.local/state/ai-dev-kit/social-accounts.json"
```

Add another account without replacing the inventory:

```bash
python3 tools/personal_visibility_accounts.py capture \
  --append \
  --output "$HOME/.local/state/ai-dev-kit/social-accounts.json"
```

Validate and generate a plan-aware report:

```bash
python3 tools/personal_visibility_accounts.py validate \
  "$HOME/.local/state/ai-dev-kit/social-accounts.json"

python3 tools/personal_visibility_accounts.py report \
  "$HOME/.local/state/ai-dev-kit/social-accounts.json" \
  --require-capability profile_read \
  --require-capability analytics_read \
  --require-entitlement advanced_audience_insights
```

The report shows the exact plan label/class, verification state, evidence source/time, account eligibility, fit score, and whether a premium feature is actually verified. The tier label is never a direct scoring factor. A verified premium feature requires evidence from that account's Billing/Plan UI; user-attested or documentation-only claims remain unverified. Operational `granted` access must reflect an actual approved integration scope; use `manual_only` for browser/UI-only workflows.

Inventory and report files are created outside the repository with mode `0600`; newly created parent directories use mode `0700`. Existing files are not overwritten implicitly. `--append` adds a new opaque account reference and rejects duplicates. Email, handles, account IDs, credentials, cookies, raw exports, and screenshots are rejected or excluded. This is a local data-entry tool, not live account discovery.

Actual account inventory and the first growth experiment remain blocked until the account owner explicitly supplies verified account facts and authorizes the intended read-only scope. No real account was inspected in this branch.


### Evidence freshness

Verified plan-tier and premium-entitlement evidence expires after **30 days**. A future-dated observation more than five minutes ahead of the local clock is rejected as stale/invalid. The report downgrades expired plan evidence to `unverified`; expired premium entitlements are omitted from the verified set and treated as unknown/conditional. Refresh the account's Billing/Plan UI evidence before relying on an expired premium feature. This freshness rule does not change fit scores and does not make a paid tier a score factor.


## V8b — read-only profile audit and 30-day experiment planning

V8b consumes the private inventory created by PV-30 and a manually populated profile-audit session. It validates fresh plan/entitlement evidence, read-only access, and one platform-native baseline metric before proposing a 30-day experiment.

See [V8b workflow and safety contract](personal-visibility-v8b.md). The tool is offline: it does not log in, scrape profiles, call platform APIs, publish, schedule, message, follow, comment, change profiles, or buy upgrades. A paid tier is not a direct growth score factor; only a specific, fresh, verified entitlement can satisfy a required feature gate.
