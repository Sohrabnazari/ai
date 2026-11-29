# Phase 13 — Provider account entitlement discovery and routing

## Goal

Select work against the provider accounts and subscription tiers actually available to the operator, rather than assuming that a model alias, installed CLI, or generic provider integration implies account entitlement.

This phase is provider-neutral. It complements Phase 11 model/cost routing and Phase 12 Claude usage-aware recovery. It does not replace either system or introduce another usage ledger.

## Repository audit and non-duplication

This branch is stacked on the Phase 13 account-entitlement implementation branch, which itself builds on Phase 12 P7. The following existing work was read and reused:

- PR #26: provider-neutral cost-aware routing and append-only usage events.
- PR #27: opt-in Claude Pro + Grok subscription profile.
- PR #37 and #51: Claude subscription routing, capability snapshots, and efficiency policy.
- PR #43 and #50: routing observability and adaptive routing.
- PR #57 and #60: Claude Max machine profile and cross-platform bootstrap.
- PR #77/#80: competing Claude runtime compatibility evidence branches.
- PR #81: authoritative usage gate, pause/resume, and recovery contracts.
- Existing Phase 13 branch: strict inventory schema, local-private template, offline inventory CLI, synthetic fixture, fail-closed evaluator, and regression tests.

Those deliver routing policies, model capability contracts, and usage/recovery controls. Phase 13 adds the missing cross-provider account-tier inventory that distinguishes plan identity, model entitlement, billing mode, and authoritative quota freshness. This follow-up makes the report expose the actual recorded tier and evidence, adds explicit Free-tier semantics, and runs the Phase 13 checks in CI.

## Account inventory model

Each local account record contains only:
- A locally chosen pseudonymous reference such as claude-primary; never an email, provider account ID, cookie, OAuth token, API key, or session ID.
- Provider and product (for example, OpenAI/ChatGPT, Anthropic/Claude Code, xAI/Grok, Cursor, or Google/Gemini).
- Observed plan tier (free, paid_individual, paid_team, enterprise, custom, or unknown) and optional display name.
- Subscription state and billing mode (subscription, included, api_metered, local, or unknown).
- Authentication status, explicit model/feature capability evidence, and a separately sourced quota signal.
- Timestamp and provenance for every claim.

Plan evidence and quota evidence are separate. A paid tier does not imply a specific model is enabled, a quota is currently available, or an allowance is unlimited. A CLI being installed does not prove that it is authenticated or entitled to a paid feature.

A verified Free-tier account may have subscription_status=not_applicable and billing_mode=included. It can be account-eligible for capabilities explicitly recorded as available, but dispatch remains blocked until a fresh authoritative quota signal is recorded. Free does not mean unlimited, and missing quota is not interpreted as available.

## Fail-closed eligibility

The evaluator returns two distinct decisions:

1. Account eligibility: known plan tier with evidence, verified authentication, an active/trial subscription (or a Free tier with not_applicable subscription state), an allowed billing mode, and explicit enabled-model evidence.
2. Dispatch eligibility: account eligibility plus a fresh (maximum 24 hours by default), authoritative, available quota signal from an official account API or provider account UI.

Unknown, estimated, stale, or unavailable quota never becomes an available allowance. API-metered credentials are never re-labelled as subscription access. Unknown tier, auth, or model access is ineligible. No automatic account switching, quota pooling, or plan upgrades are allowed.

Phase 12 P7 remains the run-time safety gate for Claude pause/resume. This provider-neutral inventory is an input to routing, not a replacement for P7's per-run usage decision.

## Local tool

The utility is deliberately offline and standard-library only. It does not inspect browser profiles, provider credential stores, environment variables, local auth databases, or hidden account APIs. It does not log in, make network requests, execute provider CLIs, or write private data to this repository.

Create a private local inventory:

~~~bash
python3 tools/account_entitlements.py init --output ~/.config/ai-dev-kit/account-entitlements.json
~~~

The command creates the file exclusively and sets mode 0600. Populate it from the provider account UI or a supported official account source. Use a pseudonymous account_ref. Do not paste credentials, email addresses, account IDs, cookies, session IDs, or raw usage exports.

Validate and report:

~~~bash
python3 tools/account_entitlements.py validate ~/.config/ai-dev-kit/account-entitlements.json
python3 tools/account_entitlements.py report ~/.config/ai-dev-kit/account-entitlements.json
~~~

The report now exposes the recorded provider/product, plan tier/name, subscription state, billing mode, authentication status, model capability evidence, quota state/source/freshness, account eligibility, dispatch eligibility, and denial reasons. It deliberately omits raw evidence references and sensitive account identifiers. The report is local stdout; redirect it only to a private destination.

The checked-in example is intentionally empty. The checked-in test fixture is synthetic and is not evidence of any real account or subscription.

## Six subphases

| ID | Deliverable | State | Exit evidence |
|---|---|---|---|
| U1 | Canonical privacy-safe account inventory schema | Contract added | Versioned strict schema and empty template |
| U2 | Plan-tier and subscription-state evidence | Contract added | Provenance and confidence rules; unknown remains unknown |
| U3 | Explicit model/feature entitlement evidence | Contract added | Capability evidence is independent of plan labels |
| U4 | Official provider account/quota source adapters | Planned | Supported source, terms, freshness, and live tests per provider |
| U5 | Fail-closed account and dispatch eligibility | Implemented | Validator and tests enforce tier/auth/model/quota separation, including Free-tier state |
| U6 | Local inventory init/validate/report utility | Implemented | Offline CLI, no-overwrite, owner-only file mode, plan-aware report, synthetic tests and CI |

Phase 13 contract/tooling progress: 5/6 work packages (83.3%). U4 is intentionally unimplemented until supported official account sources and their access terms are verified. Live account adapters verified: 0. No real provider account or premium tier is imported into this repository.

## Data and chart

The test fixture contains one synthetic paid-tier account, verified synthetic model access, and an unknown quota. It proves the key distinction: the account may be eligible in principle while dispatch remains blocked until authoritative quota evidence is available. A separate regression test covers a synthetic Free-tier account with no paid subscription and confirms that the missing quota still blocks dispatch.

| Metric | Value |
|---|---:|
| Synthetic accounts in fixture | 1 |
| Real user accounts imported | 0 |
| Provider account adapters verified | 0 |
| Phase 13 work packages with artifacts | 5 / 6 |
| Live dispatches performed | 0 |

~~~mermaid
xychart-beta
  title "Phase 13 work-package delivery"
  x-axis ["U1", "U2", "U3", "U4", "U5", "U6"]
  y-axis "Artifact completion (%)" 0 --> 100
  bar [100, 100, 100, 0, 100, 100]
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

Implement U4 only after identifying provider-supported account usage/entitlement sources for the specific accounts the operator chooses to connect. Start with one provider at a time, record exact source/version and freshness, and keep the runtime adapter in the AI Coding Hub repository. This public repository should continue to contain schemas, policy, validators, and reusable local tooling only.
