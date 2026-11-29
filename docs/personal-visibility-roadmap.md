# Phase 10 roadmap — Personal Visibility Agency

Phase 10 adds a reusable personal-brand/content/community capability to the AI engineering kit. It is separate from the Remote AI Hub runtime and does not store live account data in this repository.

## Nine implementation phases

| Subphase | Scope | Exit evidence | Branch status |
|---|---|---|---|
| V1 | Research AI employee/team references and license boundaries | Source-linked comparison and adoption decisions | Existing artifacts; expanded in this branch |
| V2 | Define agency scope, positioning workflow, and privacy boundary | Architecture and data ownership document | Existing artifacts |
| V3 | Define specialist roles and human approval policy | Six role definitions and publishing policy | Existing artifacts |
| V4 | Define profile, content, community, and weekly workflows | Reusable workflow specifications | Existing artifacts |
| V5 | Define task board and ticket templates | Dependency-aware board with explicit blockers | Existing artifacts |
| V6 | Define content/profile schemas and synthetic fixtures | Valid schemas, fixtures, and integrity checks | Existing artifacts |
| V7 | Register/install pack, skill, and CI validation | Manifest validation, installer test, CI pass | Existing artifacts; CI must pass on this stack |
| V8 | Audit real profiles and run a 30-day improvement cycle | Authorized baseline, approved strategy, published experiments, measured outcomes | Planned; requires separate account authorization |
| V9 | Evaluate employee runtimes and publishing adapters | Source-linked capability/license matrix, provider-neutral adapter and exact-action approval contracts, fixtures and validator | Added in this review branch; CI pending |

V1–V7 artifacts exist on the parent review branch; V9 extends the research and adapter contracts. V8 is not started: no social account has been accessed and no baseline is fabricated.

## Progress snapshot

- Phase 10 artifact subphases: 8 / 9 = 88.9% (V1–V7 and V9 have artifacts).
- Real social-media improvement: 0 / 1 profile-audit cycle verified.
- Adapter runtime tests: 0 / 1; no provider connected.
- CI: pending until GitHub Actions runs on this branch.
- Merge/release: not merged.

The 88.9% figure counts subphases with repository artifacts; it is not effort-weighted, production readiness, or evidence of account growth.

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
