# Phase 12 P8 — Account entitlement and premium-tier discovery

## Objective

Discover which provider accounts are actually connected, identify their subscription plan only when a provider-supported source exposes it, and build a verified capability matrix from the entitlements that account can use.

P8 extends Phase 12 without changing the existing P1–P7 work. It reuses Phase 11 provider registration/routing and P7's authoritative usage gate. It does not create another provider registry, usage ledger, credential store, or live runtime in this distribution repository.

## Repository audit and task selection

- Phase 11 PR #50 already defines provider adapters, runtime model discovery, subscription/API billing separation, usage provenance, and the R3 subscription-aware budget milestone.
- Phase 11 PR #37 defines Claude subscription routing, runtime capability snapshots, and a usage-event contract, but its own plan records that no account-specific runtime snapshot or authoritative allowance source has been connected.
- Phase 11 PR #26 defines the cost-aware usage ledger and routing policy; API-equivalent estimates are not subscription allowance.
- Phase 12 P7 / PR #81 already defines the authoritative usage gate and fail-closed recovery behavior.
- Phase 12 had an account-entitlement branch name before P8 work, but that ref pointed at the P7 commit and contained no P8 files or PR. This implementation uses a new branch based on the P7 branch rather than duplicating or overwriting that ref.

## Deliverables

| Area | Artifact | Purpose |
|---|---|---|
| Snapshot contract | `schemas/account-entitlement-snapshot.schema.json` | Provider account state, opaque account reference, plan evidence, entitlements, runtime compatibility, expiry, privacy |
| Policy | `registry/account-entitlement-policy.json` | Allowed discovery sources, account pinning, freshness, fail-closed capability rules |
| Validator/evaluator | `tools/account_entitlements.py` | Validate snapshots and evaluate explicit capabilities against the Phase 12 Claude subscription routing policy |
| Fixtures | `tests/platform/fixtures/account-entitlement-*.example.json` | Synthetic verified-premium and unknown-plan examples |
| Regression tests | `tests/machine/test_account_entitlements.py` | Plan evidence, entitlement gating, stale data, disabled providers, and privacy tests |
| Documentation | This guide plus Phase 12 plan and README | Adoption boundaries and phase progress |
| CI | Phase 12 validation workflow | Compile, validate fixtures, and run regression tests |

## Discovery and trust model

1. Use only provider-documented CLI output or documented provider APIs for machine-verifiable plan/entitlement facts.
2. Interactive operator confirmation may be recorded as unverified context, but it cannot unlock a capability or turn a plan into verified evidence.
3. If the provider does not expose the plan name or entitlement, record `unknown` / `unavailable`. Do not infer Max/Pro/Plus/Business from model names, CLI presence, token counts, pricing, or user assumptions.
4. A plan tier is descriptive metadata. It does not grant every premium feature. Each capability requires its own verified evidence and a passing runtime compatibility check.
5. The account must be connected, explicitly selected, and pinned to a run. No automatic account switching or identity fallback is permitted.
6. The provider must also be enabled by the existing Claude subscription routing policy. An account snapshot cannot enable a disabled provider.

## Account and capability model

- `account_ref` is an opaque local-generated reference. It is not an email, provider account ID, or credential.
- `plan.tier_class` is one of free, standard, premium, enterprise, or unknown. Provider-specific plan names remain opaque; no plan price or quota is inferred.
- `plan.status=verified` requires a provider-documented source and evidence reference. Operator confirmation remains unverified.
- Every entitlement is evaluated independently. An account may have a verified plan while a particular model, parallel-session feature, context window, or usage-reporting capability remains unknown.
- Capability availability requires verified provider documentation or a successful runtime probe. Unknown or stale evidence denies the capability.
- P7 remains the source of truth for run-time usage decisions. P8 does not treat plan tier, token telemetry, or estimated cost as remaining quota.

## Privacy and security boundaries

- Never inspect browser cookies, OAuth/session files, keychains, environment secrets, or private provider endpoints.
- Never scrape account pages or reverse-engineer undocumented APIs.
- Never store emails, usernames, provider account IDs, credentials, access tokens, browser state, or private usage exports in the public repository.
- Real snapshots belong in a local private runtime store. Only synthetic fixtures belong here.
- Account selection is explicit and immutable for a run. Switching accounts requires stopping the run and an operator-approved new run.
- Unknown, stale, or contradictory evidence fails closed.

## Example commands

Validate a sanitized local snapshot:

```bash
python3 tools/account_entitlements.py tests/platform/fixtures/account-entitlement-premium.example.json
```

Evaluate one capability:

```bash
python3 tools/account_entitlements.py tests/platform/fixtures/account-entitlement-premium.example.json --capability model:opus --now 2026-11-29T13:00:00Z
```

These commands validate synthetic examples. They do not connect to a real account or prove the account's actual subscription plan.

## P8 delivery phases

| Sub-phase | Deliverable | State |
|---|---|---|
| 1 | Audit existing Phase 11/12 branches and avoid duplicate usage/account systems | Complete |
| 2 | Versioned account-entitlement snapshot schema and privacy policy | Complete |
| 3 | Synthetic verified-premium and unknown fixtures | Complete |
| 4 | Fail-closed capability evaluator and account pinning rules | Complete |
| 5 | Regression tests and CI integration | In progress — GitHub Actions startup failure before jobs; tests not executed |
| 6 | Live provider-native discovery adapter and local private snapshot store | Planned; separate runtime integration |

**P8 contract delivery: 4/6 complete (66.7%), 1/6 in progress, 1/6 planned.**  
**Live account discovery: 0 providers verified.**  
**Real account snapshots: 0.**  
**Runtime capability evidence: synthetic fixtures only.**

```mermaid
xychart-beta
  title "P8 delivery sub-phases"
  x-axis ["Complete", "In progress", "Planned"]
  y-axis "Sub-phases" 0 --> 6
  bar [4, 1, 1]
```

## Acceptance criteria

- [x] Snapshot schema separates account state, plan evidence, capability evidence, and runtime compatibility.
- [x] Premium tier alone cannot unlock a model or feature.
- [x] Operator-confirmed plan names remain unverified.
- [x] Disabled providers cannot become eligible through account snapshots.
- [x] Unknown, disconnected, unselected, stale, and expired snapshots fail closed.
- [x] Public fixtures contain synthetic data only.
- [ ] CI compiles and runs the validator/tests successfully.
- [ ] Runtime adapter discovers account state through documented provider-native interfaces.
- [ ] At least one real account's plan and capabilities are verified without storing personal identifiers or credentials.

The final three gates are not claimed complete by this repository-only PR. The live adapter and private storage belong in the separate AI Coding Hub runtime after the contract is reviewed.
