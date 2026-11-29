# Phase 13 — Provider account entitlement discovery and routing

## Goal

Select work against the provider accounts and subscription tiers actually available to the operator, rather than assuming that a model alias, installed CLI, or generic provider integration implies account entitlement.

This phase is provider-neutral. It complements Phase 11 model/cost routing and Phase 12 Claude usage-aware recovery. It does not replace either system or introduce another usage ledger.

## Repository audit and non-duplication

This follow-up stacks on the local plan-tier capture work in PR #107 (`feat/phase-13-local-account-entitlement-discovery-2026-11-29`). Its Phase 13 foundation already supplies:
- A strict local-private account inventory schema and empty template.
- Plan-tier, subscription-state, authentication, capability, billing, and quota evidence fields.
- Fail-closed account eligibility and dispatch eligibility evaluation.
- Offline init/validate/report tooling and synthetic regression tests.

Related work reused rather than duplicated:
- PR #26: provider-neutral cost-aware routing and append-only usage events.
- PR #27: opt-in Claude Pro + Grok subscription profile.
- PR #37 and #51: Claude subscription routing, capability snapshots, and efficiency policy.
- PR #43 and #50: routing observability and adaptive routing.
- PR #57 and #60: Claude Max machine profile and cross-platform bootstrap.
- PR #77/#80: competing Claude runtime compatibility evidence branches.
- PR #81: authoritative usage gate, pause/resume, and recovery contracts.

Those artifacts do not inspect local executable availability or provide an operator-guided workflow to capture plan tiers from provider account pages. This PR extends the existing U6 local tooling milestone; it does not add a second inventory schema or usage ledger.

## Account inventory model

Each local account record contains only:
- A locally chosen pseudonymous reference such as `openai-primary`; never an email, provider account ID, cookie, OAuth token, API key, or session ID.
- Provider and product (OpenAI/ChatGPT, Anthropic/Claude, xAI/Grok, Cursor, or Google/Gemini).
- Observed plan tier (free, paid_individual, paid_team, enterprise, custom, or unknown) and optional display name.
- Subscription state and billing mode (subscription, included, api_metered, local, or unknown).
- Authentication status, explicit model/feature capability evidence, and a separately sourced quota signal.
- Timestamp and provenance for every claim.

Plan evidence and quota evidence are separate. A paid tier does not imply a specific model is enabled, a quota is currently available, or an allowance is unlimited. A CLI being installed does not prove that it is authenticated or entitled to a paid feature.

## Local discovery workflow

The `tools/account_entitlement_discovery.py` utility provides an executable-presence-only doctor, an opt-in Anthropic auth probe, guided account-UI plan capture, and a local eligibility report.

### 1. Detect installed provider CLI executables

~~~bash
python3 tools/account_entitlement_discovery.py doctor
~~~

The doctor checks only whether a small, fixed list of executable names exists on `PATH`:
- OpenAI: `codex`
- Anthropic: `claude`
- xAI: `grok`; `agent` is shown only as an ambiguous candidate
- Cursor: `cursor-agent`
- Google: `gemini`

It does not execute those binaries, read credential stores, inspect browser profiles, inspect environment variables, check login status, or infer a subscription plan. A detected executable is not proof of an account or entitlement.

### 2. Verify the current Claude CLI login (opt-in)

~~~bash
python3 tools/account_entitlement_discovery.py probe-auth --provider anthropic
~~~

This runs exactly the documented `claude auth status` command for the currently selected Claude CLI profile. The CLI may read its own local authentication state. The tool retains only the allowlisted authentication method, coarse status, and optional login expiry; it discards `configDirectory`, raw stdout/stderr, and all credential values. The command is bounded by an eight-second timeout and receives only a small environment allowlist; API-key environment variables are not forwarded.

This probe does **not** discover the subscription tier, billing mode, model entitlements, remaining quota, or other configured accounts. In particular, `oauth_token` does not prove subscription billing; the billing mode and plan tier must still be read from the provider account UI. API-key methods must be recorded as API-metered. Unsupported/third-party/unknown methods fail closed.

The probe is based on the official [Claude Code CLI reference](https://code.claude.com/docs/en/cli-reference), which documents the JSON fields `authMethod`, `configDirectory`, and (from CLI v2.1.318) `loginExpiresAt`.

### 3. Capture a plan tier from the official account UI

~~~bash
python3 tools/account_entitlement_discovery.py capture --provider openai
python3 tools/account_entitlement_discovery.py capture --provider anthropic --probe-auth
python3 tools/account_entitlement_discovery.py capture --provider xai
python3 tools/account_entitlement_discovery.py capture --provider cursor
python3 tools/account_entitlement_discovery.py capture --provider google
~~~

The guided capture asks for a non-identifying alias, plan tier, exact plan label, subscription state, billing mode, and model names explicitly shown as available. With `--probe-auth` on Anthropic, authentication method/status and optional expiry come from the sanitized local CLI probe; without it, authentication remains self-reported. Plan/model evidence is marked as an observed provider-account-UI claim. Quota remains `unknown` by design.

The default inventory path is `~/.config/ai-dev-kit/account-entitlements.json` (or `$XDG_CONFIG_HOME/ai-dev-kit/account-entitlements.json`). Files are written with mode `0600`; the tool refuses repository paths and symlink destinations. Existing aliases require the explicit `--replace-existing` flag.

### 4. Review eligibility without treating a plan as quota

~~~bash
python3 tools/account_entitlement_discovery.py report
python3 tools/account_entitlements.py validate ~/.config/ai-dev-kit/account-entitlements.json
~~~

The report shows plan tier/name, account eligibility, dispatch eligibility, and denial reasons. A paid plan with verified model access may be account-eligible while dispatch remains blocked because authoritative available quota has not been recorded.

## Fail-closed eligibility

The evaluator returns two distinct decisions:

1. Account eligibility: known plan tier with evidence, verified authentication, active/trial account state, an allowed billing mode, and explicit enabled-model evidence.
2. Dispatch eligibility: account eligibility plus a fresh (maximum 24 hours by default), authoritative, available quota signal from an official account API or provider account UI.

Unknown, estimated, stale, or unavailable quota never becomes an available allowance. API-metered credentials are never re-labelled as subscription access. Unknown tier, auth, or model access is ineligible. No automatic account switching, quota pooling, or plan upgrades are allowed.

Phase 12 P7 remains the run-time safety gate for Claude pause/resume. This provider-neutral inventory is an input to routing, not a replacement for P7's per-run usage decision.

## Six subphases

| ID | Deliverable | State | Exit evidence |
|---|---|---|---|
| U1 | Canonical privacy-safe account inventory schema | In progress | Strict schema and empty local-private template |
| U2 | Plan-tier and subscription-state evidence | In progress | Provenance/confidence model; unknown remains unknown |
| U3 | Explicit model/feature entitlement evidence | In progress | Capability evidence independent of plan labels |
| U4 | Official provider account/quota source adapters | Planned | Supported source, terms, freshness, and live tests per provider |
| U5 | Fail-closed account and dispatch eligibility | In progress | Evaluator and synthetic regression coverage |
| U6 | Local inventory, CLI discovery, and guided plan-tier capture | In progress — extended in this PR | Offline doctor, guided capture, private local write, plan-aware report |

**Phase 13 has 6 subphases. Five of six (83.3%) have implementation artifacts; none is accepted complete yet.** U6 now includes an opt-in Claude CLI auth-status probe. U4 remains planned until supported official account/quota sources and their access terms are verified. Auth-only CLI probe coverage: 1/5 providers; account/usage adapters verified: 0. CI and owner review for this extension are pending.

## Data and chart

The existing test fixture contains one synthetic paid-tier account, synthetic model access, and unknown quota. It is not a real account. The new discovery workflow adds no real account records to the repository.

| Metric | Value |
|---|---:|
| Synthetic accounts in fixture | 1 |
| Real user accounts imported | 0 |
| Auth-only CLI probes implemented | 1 / 5 |
| Provider account/quota adapters verified | 0 |
| Phase 13 work packages with implementation artifacts | 5 / 6 |
| Live dispatches performed | 0 |
| Account credentials/identifiers committed | 0 |

~~~mermaid
xychart-beta
  title "Phase 13 work-package artifact coverage"
  x-axis ["U1", "U2", "U3", "U4", "U5", "U6"]
  y-axis "Artifact coverage (%)" 0 --> 100
  bar [100, 100, 100, 0, 100, 100]
~~~

This chart measures repository artifacts only. It does not claim account verification, quota availability, or production routing readiness.

## Security and operational constraints

- Account inventory remains local-private; never commit a populated inventory.
- No provider credentials, cookies, account identifiers, emails, or raw usage exports are stored.
- No scraping, undocumented endpoint, token extraction, account sharing, quota pooling, geographic restriction bypass, or subscription identity switching.
- The default doctor checks executable presence only. Only the explicit Anthropic `probe-auth` command runs a provider CLI; it invokes `claude auth status` and discards raw output/configuration paths.
- Plan/model values are operator-observed from the provider account UI; authentication status is self-reported.
- Quota remains unknown until an authoritative supported source is available. A plan tier alone never authorizes dispatch.
- Human approval is required to link accounts or change plan/billing configuration.
- Subscription usage, included plan allowance, API metering, local inference, and API-equivalent estimates remain distinct accounting categories.

## Next implementation gate

Implement U4 only after identifying provider-supported account usage/entitlement sources for the specific accounts the operator chooses to connect. Start with one provider at a time, record exact source/version and freshness, and keep live account adapters in the AI Coding Hub runtime repository. This public repository should continue to contain schemas, policy, validators, and reusable local tooling only.
