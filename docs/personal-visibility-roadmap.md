# Phase 10 roadmap — Personal Visibility Agency

Phase 10 is a reusable, human-governed personal visibility capability. It remains separate from the Remote AI Hub runtime. Account identifiers, credentials, drafts, contacts, billing evidence, and analytics exports belong in private storage, not this repository.

## Ten implementation subphases

| Subphase | Scope | Exit evidence | Branch status |
|---|---|---|---|
| V1 | Research AI employee/team references and license boundaries | Source-linked comparison and adoption decisions | Existing artifacts |
| V2 | Define agency scope, positioning workflow, and privacy boundary | Architecture and data ownership document | Existing artifacts |
| V3 | Define specialist roles and human approval policy | Six role definitions and publishing policy | Existing artifacts |
| V4 | Define profile, content, community, and weekly workflows | Reusable workflow specifications | Existing artifacts |
| V5 | Define task board and ticket templates | Dependency-aware board with explicit blockers | Existing artifacts |
| V6 | Define content/profile schemas and synthetic fixtures | Valid schemas, fixtures, and integrity checks | Existing artifacts |
| V7 | Register/install pack, skill, and CI validation | Manifest validation, installer test, CI pass | Existing artifacts; parent CI startup failure remains unresolved |
| V8 | Audit real profiles and run a 30-day improvement cycle | Authorized baseline, approved strategy, published experiments, measured outcomes | Planned; requires account authorization |
| V9 | Evaluate employee runtimes and publishing adapters | Source-linked capability/license matrix, provider-neutral adapter and exact-action approval contracts | Implemented as draft PR #82; Actions startup failure, no jobs executed |
| **V10** | **Account inventory, verified plan entitlements, and account-aware growth planning** | **Private account schema, guided local capture/report CLI, separate tier/entitlement/API-access evidence, deterministic planner, synthetic tests** | **Artifacts added in this review branch; CI pending** |

V8A's synthetic 30-day rehearsal is in draft PR #83, based on PR #54; it is a sibling stack and is not included in this V9-based branch. It is not live account evidence.

The provider-account subscription entitlement workstream (Phase 11/12 PRs #91, #93, #97, #98, #100, and #101) is separate from this social-platform account inventory. PR #92 was closed as a duplicate of that provider-account work; this V10 branch does not duplicate those AI coding account contracts.

## Progress snapshot

- Phase 10 repository-artifact coverage: **9 / 10 subphases = 90%** (V1–V7, V9, and V10 have artifacts).
- V10 artifact delivery: **5 / 6 steps = 83.3%** (schema, evidence model, planner, synthetic validation, and private capture/report CLI); authorized real-account inventory and the first growth experiment remain blocked.
- Actual account inventory verified: **0 / 1**.
- Real subscription tiers/entitlements verified: **0 / 1**.
- Real profile audit and growth cycle verified: **0 / 1**.
- Live publishing or community actions: **0**.
- CI for this branch: pending until GitHub Actions runs. Parent PR #82's latest run failed at startup before creating jobs; no tests ran there.
- Merge/release: not merged.

The 90% number counts subphases with repository artifacts. It is not effort-weighted progress, production readiness, or measured audience growth.

## V10 — account-aware planning sequence

| Work package | Scope | State |
|---|---|---|
| V10.1 | Account inventory schema and provenance model | Artifacts present |
| V10.2 | Separate plan tier, individual entitlements, and operational/API access | Artifacts present |
| V10.3 | Deterministic account-aware growth ranking | Artifacts present |
| V10.4 | Synthetic fixture, validator, regression tests, and CI | Artifacts present; CI pending |
| V10.5 | Local-private guided capture, validation, and plan-aware report | Added in this follow-up |
| V10.6 | Authorized real-account verification and first measurable experiment | Blocked pending account scope and evidence |

1. Inventory accounts only when the user explicitly identifies or authorizes them; use opaque references.
2. Verify the exact subscription label and evidence source from the account's billing/settings UI.
3. Verify each plan entitlement separately. Never infer an enabled feature from a tier name.
4. Verify operational access separately: API scopes, account eligibility, read-only analytics, draft, publish, schedule, and community actions.
5. Score channel fit using objective (30%), audience (25%), content (20%), measurement readiness (15%), and effort (10%). Tier name is not a direct score factor.
6. Require verified entitlements for any premium-dependent strategy. Unknown/unverified means conditional, not available.
7. Select experiments from already available accounts first. Do not recommend buying a plan upgrade to increase a score.
8. Define baseline, target, reporting window, and stop condition before any experiment. All external writes remain human-approved and payload-bound.

## V10 acceptance gates

- Inventory and growth-plan schemas validate with synthetic fixtures.
- The offline planner is deterministic and has no network or account-write behavior.
- Unconnected accounts are blocked; unknown capabilities and entitlements remain conditional.
- Paid plan status does not imply API access.
- Missing account evidence never becomes zero or a fabricated baseline.
- The first live plan is created only after the user authorizes account scope and supplies/authorizes read-only evidence.

See [account-aware growth workflow](personal-visibility-account-aware-growth.md), [employee/publisher integration evaluation](personal-visibility-integration-evaluation.md), and [synthetic V8A rehearsal](personal-visibility-dry-run.md).
