# Phase 10 roadmap — Personal Visibility Agency

Phase 10 adds a reusable personal-brand/content/community capability to the AI engineering kit. It is separate from the Remote AI Hub runtime and does not store live account data in this repository.

## Eight implementation phases

| Subphase | Scope | Exit evidence | Branch status |
|---|---|---|---|
| V1 | Research AI employee/team references and license boundaries | Source-linked comparison and adoption decisions | Artifacts present on review branch |
| V2 | Define agency scope, positioning workflow, and privacy boundary | Architecture and data ownership document | Artifacts present on review branch |
| V3 | Define specialist roles and human approval policy | Six role definitions, publishing policy, and role-specific correction boundaries | Role contracts extended; CI pending |
| V4 | Define profile, content, community, weekly, and performance workflows | Reusable workflow specifications plus explicit routine schedule | Operating contracts added; CI pending |
| V5 | Define task board and ticket templates | Dependency-aware board with explicit blockers | Artifacts present on review branch |
| V6 | Define content/profile schemas and synthetic fixtures | Valid schemas, fixtures, and integrity checks | Artifacts present on review branch |
| V7 | Register/install pack, skill, and CI validation | Manifest validation, installer test, CI pass | Artifacts present; CI must pass on this branch |
| V8 | Audit real profiles and run a 30-day improvement cycle | Authorized baseline, approved strategy, published experiments, measured outcomes | Partially rehearsed; live cycle blocked |

### V8 acceptance split

- **V8a — offline rehearsal:** synthetic 30-day fixture, four platform-native metric series, deterministic report generation, privacy checks, and zero external writes. Added on the follow-up review branch; CI result pending.
- **V8b — live account cycle:** real profile audit, approved strategy, and measured experiments. Not started; requires explicit account/data authorization. This repository branch does not connect accounts or hold private exports.

## Progress snapshot

- Core phase artifacts: 7 / 8 subphases = 87.5%; V8 is not counted complete.
- V8 subchecks: 1 / 2 rehearsed (V8a); 0 / 1 live account cycle verified (V8b).
- Real social-media improvement: 0 / 1 profile-audit cycle verified.
- CI status: pending until GitHub Actions runs on the follow-up branch.
- Merge/release status: not merged.

The 87.5% figure measures presence of V1–V7 artifacts on the stacked review branch, not effort, production readiness, or account improvement. Synthetic values are test data and must never be presented as the user's baseline or results.

Schedule, correction, and reporting contracts are documented in [the operating model](personal-visibility-operations.md). They are not active jobs and do not authorize account access or external writes.

See [the synthetic dry-run report](personal-visibility-dry-run.md) and run `python3 tests/platform/validate_personal_visibility_cycle.py` to reproduce its integrity checks.
