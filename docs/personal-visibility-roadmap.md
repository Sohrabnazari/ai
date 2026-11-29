# Phase 10 roadmap — Personal Visibility Agency

Phase 10 adds a reusable personal-brand/content/community capability to the AI engineering kit. It is separate from the Remote AI Hub runtime and does not store live account data in this repository.

## Ten implementation subphases

| Subphase | Scope | Exit evidence | Branch status |
|---|---|---|---|
| V1 | Research AI employee/team references and license boundaries | Source-linked comparison and adoption decisions | Existing artifacts; expanded in this branch |
| V2 | Define agency scope, positioning workflow, and privacy boundary | Architecture and data ownership document | Existing artifacts |
| V3 | Define specialist roles and human approval policy | Six role definitions and publishing policy | Existing artifacts |
| V4 | Define profile, content, community, and weekly workflows | Reusable workflow specifications | Existing artifacts |
| V5 | Define task board and ticket templates | Dependency-aware board with explicit blockers | Existing artifacts |
| V6 | Define content/profile schemas and synthetic fixtures | Valid schemas, fixtures, and integrity checks | Existing artifacts |
| V7 | Register/install pack, skill, and CI validation | Manifest validation, installer test, CI pass | Existing artifacts; CI must pass on this stack |
| V8 | Audit real profiles and run a 30-day improvement cycle | Read-only audit session, verified account eligibility, 30-day experiment plan; live evidence and measured outcomes | In progress (V8b offline tooling); real-account audit blocked pending explicit authorization |
| V9 | Evaluate employee runtimes and publishing adapters | Source-linked capability/license matrix, provider-neutral adapter and exact-action approval contracts, fixtures and validator | Draft PR #82; CI pending |
| **V10** | **Account inventory, verified social plan entitlements, and account-aware growth planning** | **Private account schema, separate tier/entitlement/API-access evidence, deterministic planner, synthetic tests, local capture/report CLI** | **Artifacts added in this review branch; CI pending** |

V1–V7 artifacts exist on the parent review branch; V9 adds employee/publisher integration contracts and V10 adds social-account-aware growth planning. V8b offline tooling is now present; live profile audit and measured growth remain blocked pending explicit account authorization. PR #83 contains the separate V8A synthetic rehearsal; it is a sibling draft based on PR #54, not live account evidence and not part of this V9 stack. AI coding-provider subscription discovery is a separate Phase 11/12 workstream (PRs #91, #93, #97, #98, #100, #101); PR #92 was closed as a duplicate. This V10 does not duplicate those provider-account contracts.

## Progress snapshot

- Phase 10 repository-artifact coverage: **10 / 10 subphases = 100%** (V1–V10 have repository artifacts; V8b tooling is not live account evidence).
- V10 artifact delivery: **5 / 6 steps = 83.3%** (schema, provenance model, deterministic planner, synthetic validation, and private capture/report CLI); authorized real-account inventory and the first growth experiment remain blocked.
- Actual social accounts inspected: **0**; real plan tiers/entitlements verified: **0**.
- Real social-media improvement: 0 / 1 profile-audit cycle verified. V8b tooling is present, but no real profile or analytics data has been captured.
- Adapter runtime tests: 0 / 1; no provider connected.
- CI: GitHub Actions run #1429 ended in `startup_failure` before any jobs were created; no tests ran.
- Merge/release: not merged.

The 100% figure counts repository artifacts across all ten subphases; it is not effort-weighted, production readiness, or evidence of account growth. Live social account audit and measured growth remain 0/1.

## OpenCompany employee-runtime subtrack within V9

This is a focused subtrack of V9, not a new top-level platform phase or a second orchestrator. OpenCompany is an optional executor; BrainSystem and Engineering OS remain authoritative.

| Stage | Deliverable | State |
|---|---|---|
| E1 | Source-based OpenCompany architecture, license and maturity assessment | Complete |
| E2 | Six-role mapping, task lifecycle, memory, schedule and browser boundaries | Complete |
| E3 | Versioned runtime capability and fail-closed approval contract | Complete |
| E4 | Validator, CI and roadmap integration | In progress; CI pending |
| E5 | Mock-only adapter conformance test with no network writes | Planned |
| E6 | Separately authorized read-only account/metrics baseline | Blocked pending explicit authorization |
| E7 | Human-approved publishing pilot with exact-revision approval | Planned after E5 and E6 |

**OpenCompany subtrack: 3/7 stages complete (42.9%); E4 in progress; E5/E7 planned; E6 blocked.** This is phase-count progress, not effort or production readiness. Evidence to date is source review and synthetic contracts: zero live runtime tests, zero connected accounts, and zero external writes.

```mermaid
xychart-beta
  title "OpenCompany Personal Visibility subtrack"
  x-axis ["Complete", "In progress", "Planned", "Blocked"]
  y-axis "Stages" 0 --> 7
  bar [3, 1, 2, 1]
```

## Phase 10.9 implementation gates

1. Re-check upstream release and license metadata before adoption.
2. Validate capability declarations against official platform APIs and scopes.
3. Test a mock adapter with no network writes and deterministic fixtures.
4. Verify that changed payload, media, account, action, or schedule invalidates approval.
5. Record idempotency, rate-limit, failure, and analytics-provenance behavior.
6. Only after a separate user authorization may an account be connected for read-only baseline collection.
7. Publishing remains disabled until a human approves the exact final payload and destination.


## V10 work packages

| Work package | Scope | State |
|---|---|---|
| V10.1 | Account inventory schema and provenance model | Artifacts present |
| V10.2 | Separate plan tier, individual entitlements, and operational/API access | Artifacts present |
| V10.3 | Deterministic account-aware growth ranking | Artifacts present |
| V10.4 | Synthetic fixture, validator, regression tests, and CI | Artifacts present; CI pending |
| V10.5 | Local-private guided capture, validation, plan/entitlement provenance, 30-day freshness, and report | Added in this follow-up |
| V10.6 | Authorized real-account verification and first measurable experiment | Blocked pending account scope and evidence |

## Phase 10.10 — account-aware social growth gates

1. Inventory only social accounts the user explicitly identifies or authorizes; use opaque references.
2. Verify the exact platform subscription label and source/time from account settings.
3. Verify individual plan entitlements separately; never infer an enabled feature from a tier name.
4. Verify API scopes and operational access independently from subscription status.
5. Rank existing channels using objective (30%), audience (25%), content (20%), measurement readiness (15%), and effort (10%) fit. Plan tier is not a direct score factor.
6. Treat unknown/unverified features as conditional, never available; block unconnected accounts.
7. Prefer growth experiments on already available accounts. Do not recommend buying a subscription upgrade to improve a score.
8. Define baseline, target, reporting window, and stop condition before any experiment. External writes remain human-approved and exact-payload-bound.
