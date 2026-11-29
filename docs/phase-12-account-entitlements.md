# Phase 12 P8 — provider account entitlement and premium-tier discovery

## Goal

Use the provider accounts the operator already has access to, determine what each account is actually entitled to use, and route work only to capabilities verified for that account. Prefer eligible existing subscription entitlements before considering separately billed API access.

This extends the Phase 12 P7 contracts with a local Claude Code account preflight. It reuses the existing account snapshot, plan catalog, usage gate and recommendation logic; it does not add a competing usage ledger, inspect browser credentials, log in to providers, or claim that plan/usage data is exposed by the auth CLI.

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
| Policy | `registry/account-entitlement-routing-policy.json` | Prefer existing eligible accounts; deny quota evasion and silent paid fallback |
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

**Plan tier is not capability.** A plan label such as Free, Plus, Pro, Max, Team, Business, Enterprise, Premium or Ultra is descriptive metadata. It never proves that a specific model, tool, context window, or quota is available. A dispatch decision requires fresh authentication and runtime evidence for the exact capability. If the provider does not expose plan/usage information, the state remains unknown.

## Routing and safety policy

1. Discover only provider accounts explicitly connected by the operator.
2. Keep real account identity in the provider's native credential store; use opaque aliases in local runtime metadata.
3. Prefer an existing eligible subscription account with verified capability evidence.
4. Rank eligible accounts by task capability first, then authoritative remaining allowance, effective cost, and latency.
5. Treat subscription and API billing as separate budgets and transports.
6. Unknown/stale usage is not interpreted as available quota; P7's human-review/pause policy applies.
7. Do not pool quotas, switch identities, rotate accounts to evade limits, or upgrade a plan automatically.
8. API fallback or a paid upgrade requires explicit human approval and a separate budget.

The local snapshot writer and Claude auth adapter are now implemented in this branch. Multi-account inventory and live Hub routing remain runtime work. Real account snapshots must never be committed to this public repository.

## Six P8 sub-phases and progress

| # | Sub-phase | State |
|---:|---|---|
| 1 | Provider-neutral account/plan/entitlement schema | Staged in this PR |
| 2 | Local-private account snapshot and opaque alias file | In progress — single-account capture; multi-account inventory remains planned |
| 3 | Provider-specific plan/auth/model capability discovery adapters | In progress — native auth probe plus operator-confirmed plan, usage and model capture |
| 4 | Entitlement-aware eligibility and subscription-first selection policy | Staged in PR |
| 5 | Synthetic fixtures, validator, regression tests and CI | Staged in PR; CI pending |
| 6 | Real account onboarding, freshness refresh and live Hub routing integration | Planned |

**P8: 0/6 accepted complete; 5/6 sub-phases have implementation artifacts staged or in progress (83.3%).** This is artifact coverage, not live-account readiness. The native auth probe is covered by mocked tests; no real provider account has been queried by CI or this GitHub session.

```mermaid
xychart-beta
  title "P8 account entitlement sub-phase state"
  x-axis ["Staged / in progress", "Planned", "Accepted"]
  y-axis "Sub-phases" 0 --> 6
  bar [5, 1, 0]
```

## Account visibility and review boundary

The GitHub connection cannot inspect the user's Anthropic subscription. The new `python3 installer/account.py discover` command runs locally on the operator's workstation and reads only the documented `claude auth status` JSON. That command reports sign-in state and auth method; it does **not** report the paid plan tier, remaining quota, or available models. The operator must confirm the plan in Settings > Billing, usage in `/usage` or Settings > Usage, and model aliases in `/model`. Only the sanitized snapshot is written to the local-private output path; raw CLI JSON, emails, account IDs and credentials are discarded.

## Local Claude account discovery

Run this on the workstation where Claude Code is already authenticated:

```bash
python3 installer/account.py discover
python3 installer/account.py validate ~/.config/ai/claude-account.json
python3 installer/account.py recommend ~/.config/ai/claude-account.json
```

- `discover` executes `claude auth status` without invoking login/logout or reading credential files.
- The current CLI profile is the only account inspected; it does not enumerate browser sessions or switch identities.
- A logged-in Claude account is not automatically assumed to be Pro/Max/Ultra. Plan tier and active subscription status must be confirmed by the operator in Settings > Billing (or by the Team admin).
- `/usage` and `/model` remain operator-confirmed UI observations. Missing, stale or unknown evidence keeps the recommendation at `needs_human`.
- The default snapshot is `~/.config/ai/claude-account.json`, mode 0600, created only if absent, and paths inside this public repository are rejected.
- Verified Ultra behavior is recorded only when the operator confirms that Settings > Usage has no Current session bar; this is not inferred from the tier label.

## Provider references

- [Claude Code CLI reference — `claude auth status`](https://code.claude.com/docs/en/cli-reference#cli-commands): JSON auth status and documented exit codes.
- [Claude Code models, usage and limits](https://support.claude.com/en/articles/14552983-models-usage-and-limits-in-claude-code): `/model` is the account-specific model availability source; `/usage` reports current usage state.
- [Ultra plan details and verification](https://support.claude.com/en/articles/17728952-what-is-the-ultra-plan): Ultra weekly allowance and verified-account session-window behavior.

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

1. Confirm the Claude Code-only subscription boundary; the current implementation does not add Grok, Codex, API billing, or additional subscriptions.
2. Confirm that plan tier and subscription status should be operator-confirmed from Settings > Billing when no supported machine-readable plan source exists.
3. Confirm that usage and model availability must be refreshed from `/usage` and `/model` before dispatch.
4. Confirm that no real account inventory or account identity should ever be committed to this public repository.

Keep this PR draft and unmerged pending review.