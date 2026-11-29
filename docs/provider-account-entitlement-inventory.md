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

Create the inventory outside the repository. The template is created with owner-only permissions (0600) and refuses to overwrite an existing file:

    python3 tools/provider_account_inventory.py template \
      --output ~/.config/ai-native/provider-accounts.json

Run a read-only authentication probe for a symbolic account slot:

    python3 tools/provider_account_probes.py probe-auth \
      --inventory ~/.config/ai-native/provider-accounts.json \
      --account-ref acct_claude-primary --client claude-code

    python3 tools/provider_account_probes.py probe-auth \
      --inventory ~/.config/ai-native/provider-accounts.json \
      --account-ref acct_codex-primary --client codex-cli

The supported commands are Claude Code's documented claude auth status and Codex's documented codex login status. Only the auth state and an allowlisted method label are retained. Raw stdout/stderr, email, config paths, tokens, and other response fields are discarded. An observed CLI login makes an account available for inspection, but does not by itself verify which person/account the symbolic alias represents.

After checking the signed-in identity in the provider's official account UI, confirm the symbolic mapping:

    python3 tools/provider_account_probes.py confirm-account \
      --inventory ~/.config/ai-native/provider-accounts.json \
      --account-ref acct_codex-primary --confirm

Plan tier is not exposed by either CLI status command. Check the plan in the official provider account portal, then record its exact provider-defined tier label:

    python3 tools/provider_account_probes.py attest-plan \
      --inventory ~/.config/ai-native/provider-accounts.json \
      --account-ref acct_codex-primary \
      --billing-mode subscription --tier-id pro --tier-label "ChatGPT Pro"

For Claude, preserve distinctions such as Max 5x versus Max 20x and Team Standard versus Team Premium in the exact tier ID/label. Do not normalize them into one generic Max or Team tier. Other providers remain manual/unknown until their documented read-only interfaces are reviewed.

Validate and inspect the redacted report:

    python3 tools/provider_account_inventory.py validate \
      ~/.config/ai-native/provider-accounts.json

    python3 tools/provider_account_inventory.py report \
      ~/.config/ai-native/provider-accounts.json

The report distinguishes account_available from routing_ready. A CLI-observed login can make an account available for review, but routing still requires operator-verified identity, a verified plan, independently verified capability, and fresh authoritative usage. A plan label alone never enables dispatch.

The probe tool uses fixed argument arrays, no shell, no network, no web scraping, no undocumented database parsing, and no provider API invocation. It refuses to write real inventories inside the repository or through symlinks.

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
| A3 | Documented provider-specific auth and plan probes | In progress — Claude Code and Codex CLI auth-status probes; user-verified plan attestation |
| A4 | Verified model/feature capability discovery adapters | Planned |
| A5 | Usage/allowance reconciliation with authoritative-source gates | Planned |
| A6 | AI Hub routing integration, operator review and rollout | Planned |

**Progress:** 0/6 subphases accepted complete; 3/6 have initial artifacts in this PR (A1–A3); 3/6 planned. CI is the first acceptance gate. This is artifact tracking, not runtime completion. Live account probes executed in this repository: 0. Verified real account tiers: 0. Synthetic auth fixtures: 3. Runtime routing integration: 0.

## Next implementation gates

- Claude Code and Codex CLI authentication status are supported as observed-only local probes; their plan tiers still require operator verification in the official account portal.
- Verify official read-only account/plan/capability interfaces for every additional provider before implementing an adapter.
- Add versioned sanitized fixtures for each supported provider CLI/API.
- Do not treat a successful CLI login as proof of the plan tier, model entitlement, or remaining allowance.
- Keep unsupported plan and quota values explicitly unknown.
- Integrate the resulting inventory into the existing Hub R3/R8 eligibility policy rather than adding a parallel router.
- Run probes locally only after the operator explicitly chooses which provider accounts to inspect.

## Official command references

- Claude Code CLI reference, including the read-only auth status command: https://code.claude.com/docs/en/cli-reference
- OpenAI Codex workload identity troubleshooting, which documents checking the selected login method with codex login status: https://developers.openai.com/api/docs/guides/workload-identity-federation
- ChatGPT plans and current plan details: https://chatgpt.com/pricing

These command references establish authentication status/method only. They do not expose a verified subscription tier or remaining quota; the operator must check the provider's account portal for plan evidence.
