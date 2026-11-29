# Phase 10 — account-aware growth planning

## Purpose

Choose the best growth experiments from social-platform accounts the user already has, using verified connection state, platform plan tier, actual entitlements, API/tool permissions, and audience/content fit.

This V10 workstream is specifically about social channels (LinkedIn, X, GitHub, blog, and other publishing/community platforms). It is not the AI coding-provider subscription inventory. That separate Phase 11/12 workstream is represented by provider-account entitlement PRs #91, #93, #97, #98, #100, and #101; PR #92 was closed as a duplicate. Keep social account data and AI-provider subscription data in separate registries and ownership boundaries. The planner is read-only and offline. It does not connect accounts, publish, schedule, message, follow, buy subscriptions, or change profiles.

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

The fixture is explicitly synthetic and is not a representation of the user's accounts or subscriptions. Real-account V8 remains blocked until account scope and read-only data access are separately authorized.


## Private local social-account inventory utility

Use the local-only CLI to create a private inventory, add opaque account slots, validate the evidence you entered, inspect a redacted summary, and run the existing growth planner:

```bash
# Create a 0600 inventory with an unknown-by-default LinkedIn slot.
python3 tools/personal_visibility_inventory.py template \
  --platform linkedin --account-ref acct_linkedin-primary

# Add other accounts without overwriting existing records.
python3 tools/personal_visibility_inventory.py add-account \
  ~/.config/ai-native/personal-visibility/accounts.json \
  --platform github --account-ref acct_github-personal

# After checking each account's own settings, fill the local JSON and validate it.
python3 tools/personal_visibility_inventory.py validate \
  ~/.config/ai-native/personal-visibility/accounts.json
python3 tools/personal_visibility_inventory.py report \
  ~/.config/ai-native/personal-visibility/accounts.json

# Rank only accounts with verified access for the selected growth objective.
python3 tools/personal_visibility_inventory.py plan \
  ~/.config/ai-native/personal-visibility/accounts.json \
  --require-capability profile_read \
  --require-capability analytics_read \
  --require-entitlement advanced_audience_insights
```

The template starts with Unknown connection, plan, and feature states. It never logs in, reads browser cookies/tokens, calls platform APIs, or changes any account. The private file is created with POSIX mode 0600, refuses overwrite, and is never added to Git. Real account inventories are rejected when placed inside the repository. The report omits evidence references and free-form notes. The growth planner keeps tier out of the direct score: a premium plan matters only when the specific required entitlement and operational access are separately verified. The existing human-approval gate still controls publishing and other external writes.
