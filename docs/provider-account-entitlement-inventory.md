# Provider account and entitlement inventory

**Status:** R3 contract/tooling slice in progress. No real provider account has been inspected by this repository change.

## Goal

Give the AI Coding Hub a privacy-safe, evidence-backed inventory of the provider accounts actually available to the operator. Record each account's provider/client, subscription or API billing mode, plan tier, authentication state, verified capabilities, and usage-signal quality. Feed this inventory into the existing provider router; do not create a second router or usage ledger.

This fills a gap between:
- PR #29's symbolic Claude/Grok account slots and local toolchain profile (account probes not run);
- PR #37's Claude subscription policy and runtime-discovered model capability requirement;
- PR #50's provider adapter/eligibility contract and planned R3 subscription-aware auth/usage/budgets;
- PR #26's shared usage/cost ledger;
- PR #57's credential-free machine profile; and
- PR #81's rule that unknown usage pauses for human review.

## Ownership and privacy

The populated inventory is local operator data, not repository configuration. Keep it outside Git, for example:

    ~/.config/ai-native/provider-accounts.json

This repository contains only a synthetic example. Do not commit account emails, provider user IDs, organization IDs, OAuth tokens, API keys, cookies, session IDs, credential values, raw CLI output, or account portal exports.

The inventory uses symbolic references such as acct_claude-primary. Credentials remain in the provider's native local login store or a secret manager. The tool never reads environment variables, credential files, browser profiles, provider databases, or shell history.

## Evidence model

A plan tier is not a model capability, and a subscription is not API credit.

| Evidence level | Meaning | Routing use |
|---|---|---|
| authoritative | Direct official account portal or provider account API | May satisfy plan/usage evidence gates |
| operator_verified | Operator checked the official account portal and recorded the result | May satisfy plan/capability gates; not treated as provider API telemetry |
| observed | Local CLI/version/session observation | Diagnostics only; insufficient for premium-tier or quota claims |
| unknown | No evidence or unsupported source | Never infer a tier or allowance |

A provider CLI response is not automatically authoritative for subscription tier or quota. Only an official account portal or provider account API can be marked authoritative. Model availability must be separately evidenced by a provider-supported capability discovery result.

## Current supported operation

The first slice is deliberately offline and safe:

    python3 tools/provider_account_inventory.py template \
      --output ~/.config/ai-native/provider-accounts.json

    # Edit the local file after checking each provider's official account page.
    python3 tools/provider_account_inventory.py validate \
      ~/.config/ai-native/provider-accounts.json

    python3 tools/provider_account_inventory.py report \
      ~/.config/ai-native/provider-accounts.json

The template is created with owner-only permissions (0600) and refuses to overwrite an existing file. The report prints symbolic account references, provider/client, tier, auth state, capability evidence and usage state. It does not print identity or credential fields.

The base inventory utility performs no provider login, web scraping, undocumented database parsing, network call, API invocation, or CLI command execution. The optional Codex preflight below is a separate provider-specific step: it invokes only the documented Codex CLI version and login-status commands, does not call provider APIs directly, and does not read credential stores. Provider-specific probes must use documented interfaces with fixture-backed tests.

## Routing eligibility

An account is eligible only when:
1. It is connected with authoritative or operator-verified auth evidence.
2. The requested capability is explicitly available with authoritative or operator-verified evidence.
3. Billing mode is permitted by policy. API-metered billing is disabled by default.
4. Usage is not at a known limit. Unknown/unavailable usage requires human review; it is never treated as zero usage or unlimited allowance.
5. Project scope, model availability, worker policy and task approval gates from PR #50 are satisfied.

Premium tier is metadata, not a shortcut around capability discovery. Do not infer that a higher tier exposes a specific model, higher concurrency, or a particular quota without direct evidence.

Do not rotate accounts, pool allowances, or switch identities to evade limits. Do not silently fall back from a subscription to API billing or another paid provider. These rules align with PR #43, PR #50 and PR #81.

## R3 delivery plan — six subphases

| Subphase | Deliverable | State |
|---|---|---|
| A1 | Private inventory schema and redacted account/tier contract | In progress |
| A2 | Offline template, validation and summary CLI | In progress |
| A3 | Documented provider-specific auth and plan probes | In progress — Codex CLI auth observation added; plan tier remains manual/unknown |
| A4 | Verified model/feature capability discovery adapters | Planned |
| A5 | Usage/allowance reconciliation with authoritative-source gates | Planned |
| A6 | AI Hub routing integration, operator review and rollout | Planned |

**Progress:** 0/6 subphases accepted complete; 2/6 have initial artifacts in this PR; 4/6 planned. CI is the first acceptance gate. This is artifact tracking, not runtime completion. Live account probes: 0. Verified account tiers: 0. Runtime routing integration: 0.

## Next implementation gates

- Verify official read-only account/plan/capability interfaces for each provider before implementing an adapter.
- Add versioned sanitized fixtures for each supported provider CLI/API.
- Keep unsupported plan and quota values explicitly unknown.
- Integrate the resulting inventory into the existing Hub R3/R8 eligibility policy rather than adding a parallel router.
- Run probes locally only after the operator explicitly chooses which provider accounts to inspect.


## A3.1 — Codex CLI authentication observation

The first provider-specific probe is Codex because the OpenAI Codex CLI documents the read-only command sequence codex --version and codex login status. See the [OpenAI workload identity federation troubleshooting guide](https://developers.openai.com/api/docs/guides/workload-identity-federation), which explicitly references codex login status.

Run locally:

~~~bash
python3 tools/codex_account_preflight.py
python3 tools/codex_account_preflight.py --output ~/.config/ai-native/codex-auth-observation.json
~~~

The probe:
- Runs only codex --version and codex login status with a bounded timeout.
- Keeps raw CLI output in memory only; email/account identifiers and all raw text are discarded.
- Classifies authentication as connected/disconnected only when output matches a known status phrase; unknown output or timeout remains unknown.
- Emits a symbolic account alias and provider_cli/observed auth evidence.
- Leaves billing mode, ChatGPT plan tier, model capabilities, and remaining usage unknown.
- Writes optional output with mode 0600 and refuses to overwrite.

A successful login observation is not proof of ChatGPT Plus/Pro/Business/Enterprise, a particular Codex model entitlement, or available quota. The operator must separately confirm the exact plan label in the official ChatGPT account settings and record that as operator-verified plan evidence. API-key or workload-identity auth remains distinct from ChatGPT subscription authentication. The account report must remain not routing-ready until plan, capability, and authoritative usage gates are independently satisfied.

The test suite uses synthetic CLI outputs only. No Codex login was run by CI or this PR.
