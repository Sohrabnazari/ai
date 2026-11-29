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


## P9 — tier-aware dispatch decision evaluator

P9 adds a deterministic, local-only decision evaluator on top of the P8 canonical account snapshot and P7 usage/recovery contracts. It returns eligible, needs_human, paused, or blocked; it never launches a worker or dispatches a task.

The evaluator requires:
1. A structurally valid P8 Claude account snapshot with no identity or credential fields.
2. A known, active, verified plan and fresh subscription-authentication evidence.
3. No API-key environment override and a subscription authentication method.
4. Fresh, authoritative usage evidence from /usage, Settings > Usage, or an approved team-admin source.
5. Fresh exact model aliases observed through Claude Code /model.
6. A model that matches the requested agent role.

### Fixed role/model contract

| Role | Required model | Behavior |
|---|---|---|
| Advisor | Opus | Any other model is blocked |
| Worker | Haiku | Any other model is blocked |

There is no silent fallback to Sonnet, API billing, another provider, or another account. The caller evaluates the advisor and worker separately before scheduling work.

### Plan and capacity behavior

Plan tiers select the catalog workload band and usage-window interpretation; they do not prove model access or multiply concurrency. The evaluator takes the fixed maximum concurrent-session ceiling from the versioned policy (2), while P13 capacity discovery may later apply stricter runtime/host limits. Pro, Max, and verified Ultra can have different workload bands and usage windows without turning published 5x/10x allowances into concurrency multipliers.

Enterprise seat-based, Enterprise usage-based, and API PAYG are blocked by this subscription-only evaluator because their usage is separately billed or consumption-based. Team Standard/Premium require fresh organization-admin evidence and authoritative usage.

### Local commands

Evaluate the Opus advisor:

~~~bash
python3 tools/account_entitlement_decision.py \
  --snapshot ~/.config/ai-dev-kit/accounts/claude-primary.json \
  --model opus --role advisor
~~~

Evaluate a Haiku task worker:

~~~bash
python3 tools/account_entitlement_decision.py \
  --snapshot ~/.config/ai-dev-kit/accounts/claude-primary.json \
  --model haiku --role worker
~~~

The command emits a decision record only. The AI Coding Hub remains responsible for enforcing it before creating a worktree or starting an agent.

### P9 implementation phases

| Phase | Deliverable | State |
|---|---|---|
| 1 | Audit P9 branch against canonical P8 PR #93 | Complete |
| 2 | Port decision schema and evaluator without stale P8 files | Complete |
| 3 | Enforce Opus advisor / Haiku worker role mapping | Complete |
| 4 | Freshness, billing, Enterprise-seat and privacy regression tests | Complete |
| 5 | CI, documentation, roadmap and evidence contract | In progress — CI pending |
| 6 | Live account collection and AI Coding Hub dispatch integration | Planned |

**P9 artifact phases: 5/6 complete (83.3%).** CI is pending. Live account collection and runtime dispatch integration remain 0/1 and are not claimed complete.


## Phase 12 milestone state after P9

The Phase 12 roadmap now contains 9 milestones (P1–P9): 9 in progress, 0 planned, and 0 accepted complete. This is a delivery-state count, not a code-completion percentage. P9 has 5/6 implementation artifacts staged (83.3%); CI and live AI Coding Hub integration remain pending.
