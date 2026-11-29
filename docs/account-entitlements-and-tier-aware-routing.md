# Phase 12 P8 — Offline-first account entitlements and premium-tier routing

## Objective

Make account-aware routing depend on the accounts and subscription tiers the operator has actually configured, while distinguishing plan labels from verified capabilities and current allowance. The local snapshot supports offline planning; it is never an authentication credential and never authorizes a live run by itself.

This continues Phase 12 P7; it is not a new top-level platform phase. P7 remains the source of truth for pause/resume and recovery. Phase 11 remains the source of truth for model routing, provider usage events, and cost attribution.

## Existing-work audit and reuse

- PR #29 already defines a sanitized local toolchain profile with Claude/Grok account slots and provider discovery. P8 does not create a second machine inventory or credentials store.
- PR #37 defines Claude subscription-only execution and forbids API-key fallback.
- PR #43 defines model/skill routing and explicitly prohibits quota-evasion account rotation.
- PR #50 defines provider-neutral routing and leaves subscription-aware auth/usage/budget integration in R3.
- PR #57 defines credential-free machine profile portability; local authentication remains on each machine.
- PR #81 / P7 defines the authoritative usage gate, fixed account identity during a run, and human-approved recovery.
- P8 adds the missing normalized, offline-first entitlement snapshot and deterministic tier-aware account selection. It does not copy the existing usage ledger, routing policy, or machine profile.

## Data model

Each local account entry contains only:
- A user-chosen alias (never email, provider account ID, OAuth subject, or login name).
- Provider, transport, and billing mode.
- Provider-specific plan label and operator-defined tier rank. Tier ranks are comparable only within the same provider.
- Explicit capability observations, each with source, confidence, and timestamp.
- Connection/authentication state with source, confidence, and timestamp.
- Usage state with source, confidence, and timestamp.

The plan label or premium tier does not grant model/tool capabilities. A capability must have its own evidence. Provider plan names and features are not normalized into cross-provider equivalence.

## Selection policy

1. Filter by the task's ordered provider allowlist.
2. Require every task capability to be explicitly available in that account snapshot.
3. Apply the requested tier strategy within the selected provider:
   - lowest_sufficient: preserve higher tiers for tasks that need them.
   - highest_available: choose the highest configured tier when the task explicitly asks for premium capacity.
4. Preserve provider order across different providers. Never compare Claude, ChatGPT, Grok, or other vendors' tier ranks as if they were the same scale.
5. Bind the chosen account alias to the run at task start. No mid-run account switching, automatic account rotation, quota evasion, or switching after a usage limit.

## Offline-first and execution gates

- Snapshot validation and planning are local-only. The CLI makes no network calls and does not inspect login files, environment variables, cookies, OAuth state, or secrets.
- A snapshot may support planning for up to seven days, using the configured freshness policy.
- A cached snapshot cannot authorize execution. Live execution requires a fresh (default five-minute) preflight for the same alias/provider, an authenticated connection, explicit runtime capability evidence, and authoritative available usage from an official account-usage source.
- Unknown, unavailable, stale, or estimated usage cannot authorize execution. It returns needs_human; a confirmed limit returns pause.
- API-equivalent token cost is not subscription allowance. Subscription and API transports remain distinct.
- If a provider does not expose authoritative account usage, this contract cannot claim that the account is execution-eligible. The runtime must follow the provider's own documented limits and an explicitly reviewed policy; it must not fabricate quota.

## Commands

~~~bash
python3 tools/account_entitlements.py validate tests/platform/fixtures/account-entitlements.example.json
python3 tools/account_entitlements.py evaluate --snapshot tests/platform/fixtures/account-entitlements.example.json --task tests/platform/fixtures/account-routing-request.example.json --mode planning
python3 tools/account_entitlements.py evaluate --snapshot tests/platform/fixtures/account-entitlements.example.json --task tests/platform/fixtures/account-routing-request.example.json --mode execution --live-preflight tests/platform/fixtures/account-live-preflight.example.json
python3 tests/platform/test_account_entitlements.py
~~~

The fixtures are synthetic. They do not describe the operator's real accounts, plans, model access, quota, or authentication. The sample live preflight is contract evidence only, not a live provider test.

## P8 milestones and progress

| Subphase | Deliverable | Contract/artifact state | Live runtime |
|---|---|---|---|
| P8.1 | Account entitlement snapshot and task schemas | Added | Not implemented |
| P8.2 | Sanitized local account aliases and provider-specific tier metadata | Added | Not implemented |
| P8.3 | Deterministic lowest/highest tier selection | Added | Not implemented |
| P8.4 | Offline freshness, explicit capability evidence, fail-closed usage gate | Added | Not implemented |
| P8.5 | Validator, CLI, fixtures, regression tests, docs and CI | Added; CI pending | Not implemented |
| P8.6 | Provider-native entitlement/usage probes and real-account verification | Planned | Not implemented |

**P8 artifact coverage: 5/6 subphases (83.3%). Runtime verification: 0/6.** The five artifacts are staged in this draft PR; CI and owner review are still gates. No real account has been inspected.

## Security boundary

This is a local policy/data contract, not an account scraper or login manager. No credentials, account IDs, emails, session state, private usage exports, raw provider responses, or home-directory paths are stored. Do not scrape consumer account pages or reverse-engineer private endpoints. Add a provider adapter only when an official, supported interface exists and its use is explicitly approved.

## Next runtime work

The separate AI Coding Hub runtime may consume these snapshots through a local account-inventory adapter. It must:
- Obtain authentication and account usage only through supported provider interfaces.
- Refresh live preflight before dispatch and bind one account to the run.
- Preserve per-provider subscription/API billing boundaries.
- Pause and request human review on missing usage evidence or a limit.
- Expose the plan label, evidence freshness, capability decisions, and reason for each route in the operator UI.
