# Phase 13 — Provider account entitlement discovery and routing

## Goal

Select work against the provider accounts and subscription tiers actually available to the operator, rather than assuming that a model alias, installed CLI, or generic provider integration implies account entitlement.

This phase is provider-neutral. It complements Phase 11 model/cost routing and Phase 12 Claude usage-aware recovery. It does not replace either system or introduce another usage ledger.

## Repository audit and non-duplication

This branch is stacked on Phase 12 P7 because that work supplies the fail-closed usage/recovery boundary. The following existing work was read and reused:

- PR #26: provider-neutral cost-aware routing and append-only usage events.
- PR #27: opt-in Claude Pro + Grok subscription profile.
- PR #37 and #51: Claude subscription routing, capability snapshots, and efficiency policy.
- PR #43 and #50: routing observability and adaptive routing.
- PR #57 and #60: Claude Max machine profile and cross-platform bootstrap.
- PR #77/#80: competing Claude runtime compatibility evidence branches.
- PR #81: authoritative usage gate, pause/resume, and recovery contracts.

Those deliver routing policies, model capability contracts, and usage/recovery controls. They do not provide a canonical cross-provider account-tier inventory that distinguishes plan identity, model entitlement, billing mode, and authoritative quota freshness. This phase adds that missing contract and local validator.

## Account inventory model

Each local account record contains only:
- A locally chosen pseudonymous reference such as claude-primary; never an email, provider account ID, cookie, OAuth token, API key, or session ID.
- Provider and product (for example, OpenAI/ChatGPT, Anthropic/Claude Code, xAI/Grok, Cursor, or Google/Gemini).
- Observed plan tier (free, paid_individual, paid_team, enterprise, custom, or unknown) and optional display name.
- Subscription state and billing mode (subscription, included, api_metered, local, or unknown).
- Authentication status, explicit model/feature capability evidence, and a separately sourced quota signal.
- Timestamp and provenance for every claim.

Plan evidence and quota evidence are separate. A paid tier does not imply a specific model is enabled, a quota is currently available, or an allowance is unlimited. A CLI being installed does not prove that it is authenticated or entitled to a paid feature.

## Fail-closed eligibility

The evaluator returns two distinct decisions:

1. Account eligibility: known plan tier with evidence, verified authentication, active/trial account state, an allowed billing mode, and explicit enabled-model evidence.
2. Dispatch eligibility: account eligibility plus a fresh (maximum 24 hours by default), authoritative, available quota signal from an official account API or provider account UI.

Unknown, estimated, stale, or unavailable quota never becomes an available allowance. API-metered credentials are never re-labelled as subscription access. Unknown tier, auth, or model access is ineligible. No automatic account switching, quota pooling, or plan upgrades are allowed.

Phase 12 P7 remains the run-time safety gate for Claude pause/resume. This provider-neutral inventory is an input to routing, not a replacement for P7's per-run usage decision.

## Local tool

The utility is deliberately offline and standard-library only. It does not inspect browser profiles, provider credential stores, environment variables, local auth databases, or hidden account APIs. It does not log in, make network requests, execute provider CLIs, or write private data to this repository.

Create a private local inventory:

~~~bash
python3 tools/account_entitlement_inventory.py init --output ~/.config/ai-dev-kit/account-entitlements.json
chmod 600 ~/.config/ai-dev-kit/account-entitlements.json
~~~

Populate it from the provider account UI or a supported official account source. Use a pseudonymous account_ref. Do not paste credentials, email addresses, account IDs, cookies, session IDs, or raw usage exports.

Validate and report:

~~~bash
python3 tools/account_entitlement_inventory.py validate ~/.config/ai-dev-kit/account-entitlements.json
python3 tools/account_entitlement_inventory.py report ~/.config/ai-dev-kit/account-entitlements.json
~~~

The report separates account eligibility from dispatch eligibility and lists reasons for denial. The checked-in example is intentionally empty. The checked-in test fixture is synthetic and is not evidence of any real account or subscription.

## Six subphases

| ID | Deliverable | State | Exit evidence |
|---|---|---|---|
| Q1 | Canonical privacy-safe account inventory schema | Contract added | Versioned strict schema and empty template |
| Q2 | Plan-tier and subscription-state evidence | Contract added | Provenance and confidence rules; unknown remains unknown |
| Q3 | Explicit model/feature entitlement evidence | Contract added | Capability evidence is independent of plan labels |
| Q4 | Official provider account/quota source availability | In progress — PR #110 | Five provider products reviewed; supported automatic adapters remain 0/5 |
| Q5 | Fail-closed account and dispatch eligibility | Implemented in this branch | Validator and tests enforce tier/auth/model/quota separation |
| Q6 | Local inventory init/validate/report utility | Implemented in this branch | Offline CLI, no-overwrite, owner-only file mode, synthetic tests |

Phase 13 artifact coverage: 6/6 work packages (100%); accepted complete: 0/6. Q4 source research is documented for five provider products in PR #110, but supported automatic account/quota adapters remain 0/5. Live account verifications: 0. No actual provider account or premium tier has been inspected by this repository change.

## Data and chart

The test fixture contains one synthetic paid-tier account, verified synthetic model access, and an unknown quota. This proves the key distinction: the account may be eligible in principle while dispatch remains blocked until authoritative quota evidence is available.

| Metric | Value |
|---|---:|
| Synthetic accounts in fixture | 1 |
| Real user accounts imported | 0 |
| Official provider source reviews | 5 / 5 |
| Phase 13 work packages with artifacts | 6 / 6 |
| Live dispatches performed | 0 |

~~~mermaid
xychart-beta
  title "Phase 13 work-package delivery"
  x-axis ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6"]
  y-axis "Artifact completion (%)" 0 --> 100
  bar [100, 100, 100, 100, 100, 100]
~~~

The chart measures repository artifacts and local validation only, not account verification or production readiness.

## Security and operational constraints

- Account inventory remains local-private; never commit a populated inventory.
- No provider credentials, cookies, account identifiers, emails, or raw usage exports are stored.
- No scraping, undocumented endpoint, token extraction, account sharing, quota pooling, geographic restriction bypass, or subscription identity switching.
- Official account APIs or provider UI evidence must be checked for provider terms, freshness, and exact product scope before an adapter is implemented.
- Human approval is required to link accounts or change plan/billing configuration.
- Subscription usage, included plan allowance, API metering, local inference, and API-equivalent estimates remain distinct accounting categories.
- If a provider does not expose authoritative quota, account eligibility can be recorded, but automated dispatch remains blocked by this policy.

## Next implementation gate

Q4 source research is documented for five provider products in PR #110; supported automatic adapters remain 0/5 because the reviewed documentation does not establish a supported public consumer account API. Keep manual UI/operator-run CLI capture and quota=unknown as the safe default. Implement a machine adapter only after the provider documents and permits a supported interface, with exact scope, freshness, provenance, and tests. Live adapters and dispatch integration belong in the separate AI Coding Hub runtime repository. See docs/phase-13-workstream-reconciliation.md.
