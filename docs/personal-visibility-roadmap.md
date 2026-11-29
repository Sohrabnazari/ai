# Phase 10 roadmap — Personal Visibility Agency

Phase 10 adds a reusable personal-brand/content/community capability to the AI engineering kit. It is separate from the Remote AI Hub runtime and does not store live account data in this repository.

## Ten implementation subphases

| Subphase | Scope | Exit evidence | Branch status |
|---|---|---|---|
| V1 | Research AI employee/team references and license boundaries | Source-linked comparison and adoption decisions | Existing artifacts; expanded in PR #82 |
| V2 | Define agency scope, positioning workflow, and privacy boundary | Architecture and data ownership document | Existing artifacts |
| V3 | Define specialist roles and human approval policy | Six role definitions and publishing policy | Existing artifacts |
| V4 | Define profile, content, community, and weekly workflows | Reusable workflow specifications | Existing artifacts |
| V5 | Define task board and ticket templates | Dependency-aware board with explicit blockers | Existing artifacts |
| V6 | Define content/profile schemas and synthetic fixtures | Valid schemas, fixtures, and integrity checks | Existing artifacts |
| V7 | Register/install pack, skill, and CI validation | Manifest validation, installer test, CI pass | Existing artifacts; CI must pass on this stack |
| V8 | Audit real profiles and run a 30-day improvement cycle | Authorized baseline, approved strategy, published experiments, measured outcomes | Partially rehearsed offline in PR #83; live cycle blocked |
| V9 | Evaluate employee runtimes and publishing adapters | Source-linked capability/license matrix, provider-neutral adapter and exact-action approval contracts | Added in PR #82; CI pending |
| V10 | Discover account entitlements and generate capability-aware growth plans | Evidence-backed plan tier, account scopes, per-feature entitlements, growth policy, synthetic fixtures and validation | Added in this branch; CI pending |

### V8 split

- V8a — offline rehearsal: synthetic 30-day fixture, platform-native metric series, deterministic report, privacy checks, and zero external writes. Tracked in PR #83.
- V8b — live account cycle: real profile audit, verified plan/feature baseline, approved strategy, and measured experiments. Not started; requires separate explicit account/data authorization.

V8 is not complete until the live account cycle has been authorized and measured. An offline rehearsal is not account access or proof of growth.

## Progress snapshot

- Phase 10 artifact subphases: **9 / 10 = 90.0%** (V1–V7, V9, and V10 have repository artifacts).
- V8a offline rehearsal: **1 / 1 artifact set** in parallel PR #83; CI must pass before completion.
- V8b live account cycle: **0 / 1**; blocked pending explicit authorization and connected account evidence.
- Verified real account entitlements: **0 / 1**; no account plan or paid feature has been inspected.
- Verified real social-media improvement: **0 / 1** profile-audit cycle.
- Adapter runtime tests: **0 / 1**; no publisher provider connected.
- CI for this branch: pending after PR creation.
- Merge/release: not merged.

The 90.0% figure counts subphases with repository artifacts; it is not effort-weighted, production readiness, account access, or evidence of account growth.

## V10 account-entitlement acceptance gates

1. Plan tier, account eligibility, API scopes, and publisher-adapter support are recorded separately.
2. Only official account UI/API evidence can mark plan and capability states as verified.
3. Unknown, user-attested, and expired evidence cannot unlock capability-dependent actions.
4. A paid tier never implies an API permission or an unrelated platform feature.
5. Unknown limits remain unknown, not zero or guessed.
6. Growth recommendations use only verified capabilities and granted scopes; paid upgrades require a specific evidence-backed blocker and measurable value hypothesis.
7. Read-only account access cannot publish, schedule, comment, message, follow, or edit a profile.
8. Every external write remains bound to a fresh human approval for the exact payload and destination.

## Next execution order

1. Complete validator and CI for V10.
2. Run a mock-only entitlement/growth-plan conformance test with network writes disabled.
3. Keep account discovery blocked until the user chooses account scope and authorizes a read-only source.
4. Capture an evidence-backed baseline, then prepare a growth experiment using the verified plan/features.
5. Keep publishing disabled until the user approves the exact action, account, payload, and schedule.
