# Phase 12 P8 — provider account entitlement and premium-tier discovery

## Goal

Use the provider accounts the operator already has access to, determine what each account is actually entitled to use, and route work only to capabilities verified for that account. Prefer eligible existing subscription entitlements before considering separately billed API access.

This is a contract-first extension of Phase 12 P7. It does not add a competing usage ledger, inspect browser credentials, log in to providers, or claim live account discovery.

## Repository audit and non-duplication

- PR #27 already defines an opt-in Claude Pro + Grok subscription profile. It is a fixed two-provider workflow and does not provide a general entitlement inventory or runtime plan/capability discovery.
- PR #37 defines Claude-only subscription orchestration and separates subscription usage from API-equivalent cost. It does not implement account inventory across provider accounts.
- PR #43 and #50 define provider-neutral routing and capability-first eligibility. P8 consumes those principles rather than creating a second model router.
- PR #57 defines a portable Claude Max machine profile but deliberately does not inspect authentication or subscription quota.
- PR #81 (P7) defines authoritative usage gates, pause/resume, and no identity switching. P8 reuses P7 and adds account plan/capability provenance; it does not duplicate usage events or recovery.
- PR #26 adds cost-aware model policy and usage contracts. P8 does not duplicate its token ledger or pricing snapshot.

## Deliverables in this PR

| Area | Deliverable | Purpose |
|---|---|---|
| Contract | `schemas/account-entitlement-snapshot.schema.json` | Strict account, plan, billing, authentication and capability evidence |
| Policy | `registry/account-entitlement-routing-policy.json` | Provider-neutral eligibility policy; prefer existing eligible accounts |
| `installer/account.py` + `registry/claude-plan-entitlements.json` | Claude Code local doctor/template/validate/recommend flow and dated plan entitlement catalog |
| `schemas/claude-account-entitlement.schema.json` | Strict Claude-specific snapshot contract; no real account identity |
| Fixture | `tests/platform/fixtures/account-entitlement-snapshot.example.json` | Synthetic example only |
| Validator | `tools/account_entitlements.py` | Standard-library policy and fixture invariants |
| Tests | `tests/machine/test_account_entitlements.py` | Privacy, freshness/eligibility and no-rotation regressions |
| CI | `.github/workflows/phase-12-account-entitlements.yml` | Compile, validate and run regression checks |
| Docs | README, architecture, Phase 12 plan, roadmap, changelog | Ownership, phase tracking and operator behavior |

## Entitlement model

A provider account snapshot records:

- Provider and opaque local alias.
- Account availability and authentication state/method/confidence.
- Billing mode: subscription, API, managed workspace, local, or unknown.
- Plan tier, provider plan label, status, evidence source, confidence and timestamps.
- Exact model/tool/context/parallelism/usage capability evidence.
- Usage state and evidence provenance, if the provider exposes it.

**Plan tier is not capability.** A plan label such as Free, Plus, Pro, Max, Team, Business, Enterprise, Premium or Ultra is descriptive metadata. It never proves that a specific model, tool, context window, or quota is available. A dispatch decision requires an active/trial subscription, authentication verified within 60 minutes, authoritative usage within 15 minutes, model availability within 24 hours, and plan evidence within 30 days. If the provider does not expose these facts, the state remains unknown.

## Routing and safety policy

1. Discover only provider accounts explicitly connected by the operator.
2. Keep real account identity in the provider's native credential store; use opaque aliases in local runtime metadata.
3. Prefer an existing eligible subscription account with verified capability evidence.
4. Rank by exact task capability, authoritative usage state, and billing-mode preference. Do not compare raw quota units across providers unless a future runtime normalizes their semantics; multiple eligible subscriptions require operator selection.
5. Treat subscription and API billing as separate budgets and transports.
6. Unknown/stale usage is not interpreted as available quota; P7's human-review/pause policy applies.
7. Do not pool quotas, switch identities, rotate accounts to evade limits, or upgrade a plan automatically.
8. API fallback or a paid upgrade requires explicit human approval and a separate budget.

The local inventory path and provider adapters are runtime implementation work. Real account snapshots must never be committed to this public repository.

## Six P8 sub-phases and progress

| # | Sub-phase | State |
|---:|---|---|
| 1 | Provider-neutral account/plan/entitlement schema | Staged in this PR |
| 2 | Local-private account inventory and opaque alias store | Planned |
| 3 | Provider-specific plan catalog and guided local evidence capture | Claude Code profile staged; automated adapters for other providers planned |
| 4 | Entitlement-aware eligibility and subscription-first selection policy | Staged in this PR |
| 5 | Synthetic fixtures, validator, regression tests and CI | Staged in this PR; CI pending |
| 6 | Real account onboarding, freshness refresh and live Hub routing integration | Planned |

**P8: 0/6 accepted complete; 4/6 sub-phases have artifacts staged (66.7%).** The Claude-specific tier catalog and guided local evidence workflow are included, but they do not automatically inspect account state. Other provider adapters, managed local inventory, and live routing remain unimplemented. No provider account was queried by this PR.

```mermaid
xychart-beta
  title "P8 account entitlement sub-phase state"
  x-axis ["Staged in PR", "Planned"]
  y-axis "Sub-phases" 0 --> 3
  bar [4, 2]
```

## First provider-specific profile: Claude Code

The Claude-specific profile adds:
- `installer/account.py doctor`: checks whether the Claude CLI exists and whether the `ANTHROPIC_API_KEY` environment variable is present; it does not inspect authentication or read the key value.
- `installer/account.py template --output <local-file>`: creates a blank, local-only account snapshot.
- `installer/account.py validate <snapshot>`: validates the snapshot and rejects credential-like or personal identity fields.
- `installer/account.py recommend <snapshot>`: recommends a workload band only when plan evidence, current authoritative usage, and runtime model availability are present.
- `registry/claude-plan-entitlements.json`: dated published-plan baseline for Free, Pro, Max, Ultra, Team seats, Enterprise seat-based/usage-based, and API pay-as-you-go.

Example local commands:

```bash
python3 installer/account.py doctor
python3 installer/account.py template --output ~/.config/ai-dev-kit/accounts/claude-primary.json
# Fill the template using only sanitized facts from Claude Settings > Billing,
# /usage, and /model. Never paste raw output or identity/credential fields.
python3 installer/account.py validate ~/.config/ai-dev-kit/accounts/claude-primary.json
python3 installer/account.py recommend ~/.config/ai-dev-kit/accounts/claude-primary.json
```

The profile never raises P7's two-session concurrency cap based on plan tier. A dispatch recommendation requires an active/trial subscription, authentication verified within 60 minutes, authoritative usage within 15 minutes, model availability within 24 hours, and plan evidence within 30 days. Verified Ultra may remove the five-hour session gate only after explicit account verification; weekly limits and the P7 authoritative usage gate still apply. Monthly API credits and usage credits remain separate from included Claude Code subscription allowance.

## Account visibility and review boundary

No real account status is included in the committed fixtures or public registry. The connected GitHub integration does not reveal provider subscription tiers, and no provider login/account inspection was performed. After review, local runtime discovery should enumerate only explicitly connected accounts and report only the fields that providers expose.

## Acceptance criteria for runtime implementation

- [ ] List only explicitly connected accounts; no opportunistic account scraping.
- [ ] Never read/export browser cookies, OAuth state, API keys, raw account IDs, emails, payment details or passwords.
- [ ] Record plan evidence source and freshness; do not infer a paid tier.
- [ ] Verify model/tool access separately from plan label.
- [ ] Keep subscription/API/managed-workspace/local transports distinct.
- [ ] Use authoritative usage evidence; unknown/stale usage requires human review.
- [ ] Verify no quota pooling, account switching, automatic rotation, or automatic upgrades.
- [ ] Require human approval for any API fallback or paid plan change.
- [ ] Add provider-specific contract tests only for documented, supported discovery interfaces.

## Review requested

1. Confirm the provider set that should be enabled after local account discovery (Claude Code, Codex, ChatGPT, Grok, Gemini, Cursor).
2. Confirm whether operator-entered plan labels are acceptable when providers do not expose plan metadata.
3. Confirm that the runtime should prefer existing subscriptions and keep API billing disabled by default.
4. Confirm that no real account inventory or account identity should ever be committed to this public repository.

Keep this PR draft and unmerged pending review.

## Implementation added in the P8 branch

The generic contract and policy are now backed by:
- `schemas/account-entitlement-snapshot.schema.json`: provider-neutral snapshot contract.
- `registry/account-entitlement-routing-policy.json`: freshness, eligibility, subscription-first policy and explicit no-rotation/no-quota-pooling constraints.
- `tools/account_entitlements.py`: standard-library validator, freshness checks, exact-model eligibility, and subscription-first candidate evaluation. Multiple eligible subscription accounts require operator selection; API accounts are listed as approval-gated candidates and are never selected automatically.
- `tests/machine/test_account_entitlements.py`: synthetic eligibility, stale evidence, unknown usage, no-model-inference, no-rotation and API approval tests.
- `.github/workflows/phase-12-account-entitlements.yml`: P7 recovery regression plus generic and Claude-specific entitlement validation.
- `registry/claude-plan-entitlements.json`, `schemas/claude-account-entitlement.schema.json`, and `installer/account.py`: an initial Anthropic/Claude plan evidence helper. It records no real account data and does not inspect provider credentials or private account endpoints.

The Claude helper asks the operator to collect only coarse facts from `/status`, `/usage`, `/model`, and Settings > Billing. The local doctor checks only whether the Claude CLI exists and whether the `ANTHROPIC_API_KEY` environment variable is present; it never prints the variable value. Unknown, stale, near-limit, and limit-reached signals fail closed.

### Claude tier facts represented by the catalog

- Pro: Claude Code included; five-hour and weekly usage limits.
- Max: five times Pro usage every five hours and weekly.
- Ultra: ten times Pro weekly usage; no five-hour limit only for verified Ultra accounts.
- Team Standard/Premium and Enterprise seats: organization-admin evidence is required; Standard is 1.25x Pro per session, Premium is 6.25x Pro per session, and each seat has a separate weekly limit. Enterprise usage is billed at API rates.
- Free: Claude Code is not included in the published individual plan comparison.
- API PAYG and Enterprise usage-based billing remain separate from subscription execution.

Team usage is per member: Standard seats have 1.25x Pro per-session allowance; Premium seats have 6.25x Pro per-session allowance. Both have weekly limits across all models, with no published weekly multiplier. Fable is listed for Premium seats up to 50% of weekly limits. Team monthly API credits are $20 per Standard seat and $100 per Premium seat, pooled up to $500; those credits fund Claude Platform API/Agent SDK use, not interactive Claude Code or extra subscription usage. Max and Ultra have $100/$200 monthly API credits respectively, also separate from Claude Code usage. Enterprise seat pricing is a seat plus usage at API rates, so it is not treated as an included subscription allowance.

The catalog deliberately does not translate plan tiers into fixed token quotas or automatic concurrency. Runtime `/model` evidence determines actual model access; P7's authoritative usage gate must be rechecked before each dispatch.

Official sources and their capture date are recorded in `registry/claude-plan-entitlements.json`. See also [Claude pricing](https://claude.com/pricing), [Claude Code plan access](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan), [Claude Code usage and limits](https://support.claude.com/en/articles/14552983-models-usage-and-limits-in-claude-code), and [usage limits](https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work).


## P9 — Tier-aware dispatch evaluator

The evaluator is a separate deterministic layer over the P8 Claude account snapshot, catalog and routing policy. It returns a decision; it does not launch work, switch accounts, or change billing.

Run it against a private local snapshot:

```bash
python3 tools/account_entitlement_decision.py \
  --snapshot ~/.local/share/ai-dev-kit/private/claude-entitlement.json \
  --model opus
python3 tests/machine/test_account_entitlement_decision.py
```

### Eligibility gates

A Claude subscription dispatch is eligible only when all of the following are true:

1. `auth_method=claude_subscription`, authentication state is `verified`, and authentication evidence is at most 60 minutes old.
2. Subscription status is `active` or `trial`; expired/suspended subscriptions are blocked.
3. Plan evidence is verified, sourced from Claude Settings > Billing or a Team admin, and at most 7 days old. Manual/unknown sources require human review.
4. The installed Claude Code `/model` output contains the exact requested alias and is at most 24 hours old.
5. Usage evidence is authoritative, comes from a supported usage surface, and is at most 15 minutes old.
6. Usage near limit requires human review; limit reached pauses dispatch.
7. Fable 5.2 requires Claude Code v2.1.321 or later, the exact `claude-fable-5-2` alias in `/model`, and a separate, authoritative `feature_usage_evidence.fable` observation no older than 15 minutes. Ordinary Claude `/usage` cannot prove its weekly allowance.

The evaluator distinguishes `eligible`, `needs_human`, `paused`, and `blocked`. It never treats token counts or API-equivalent cost as subscription allowance.

### Fable 5.2 feature-usage gate

| Verified tier | Allowance after the supplied promotion window | Required evidence |
|---|---|---|
| Pro | Usage credits only after 2026-11-16 | Separate Fable usage + credits enabled + explicit spend approval |
| Team Standard | Usage credits only after 2026-11-16 | Team-admin plan evidence + separate Fable usage + credits enabled + explicit spend approval |
| Max / Ultra | Separate weekly Fable limit | Exact alias + authoritative Fable-specific weekly allowance state |
| Team Premium | Separate weekly Fable limit | Team-admin plan evidence + exact alias + authoritative Fable-specific weekly allowance state |

The P8 snapshot's `feature_usage_evidence.fable` record contains state, source, confidence, capture mode, billing mode, timestamp, and credit opt-in/approval. Missing, stale, manual-only, near-limit, or exhausted Fable evidence fails closed. A legacy generic `fable` alias is not accepted as proof of Fable 5.2. The one-time reset described in the release notes is not added to baseline entitlement; P9 evaluates only the current allowance shown in the selected account's Usage UI.

### Premium-tier workload growth

| Account tier | Workload band | Dispatch behavior |
|---|---|---|
| Pro | Bounded | Standard workload; requested model still requires runtime evidence |
| Max | Balanced | Broader workload band; exact model still requires runtime evidence |
| Ultra, verified | Sustained | Weekly-only usage window when verified; exact model and current usage still required |
| Ultra, unverified | Sustained with conservative guard | Retain five-hour and weekly usage window |
| Free / expired / separately billed | Not eligible for subscription dispatch | Block or require a separately approved billing workflow |

P9 does not set a concurrency value and never authorizes dispatch. Its output requires a separate Phase 13 capacity decision. PR #105 owns account/global capacity calculation; scale-up requires tested runtime capacity, two fresh authoritative usage observations, successful canaries and explicit operator approval.

### P9 delivery status

| Measure | Status |
|---|---:|
| Contract sub-phases with artifacts | 5/6 (83.3%) |
| Accepted sub-phases | 0/6 |
| Live account verification | 0 |
| Hub dispatch integration | 0/1 |
| Dispatch authorized by P9 | No — always false |
| Capacity check required | Yes |
| Capacity authority | Phase 13 subscription-account capacity engine |

~~~mermaid
xychart-beta
  title "P9 delivery evidence"
  x-axis ["Contract/tool", "Tests + CI", "Hub runtime"]
  y-axis "Steps" 0 --> 2
  bar [1, 1, 0]
~~~

The synthetic decision fixture is test data only. It does not represent the user's account or remaining usage.
