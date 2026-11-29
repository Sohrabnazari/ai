# Phase 12 P8 — account entitlement workstream reconciliation

**Status:** Phase 3 implementation is staged in the canonical projection follow-up; CI and owner review are pending. No provider account was queried and no competing PR was merged or closed by this work.

## Why reconciliation is required

The repository has overlapping drafts for provider-account inventory, plan-tier evidence, local capture, entitlement evaluation and premium-aware routing. Adding another independent account tool would create competing sources of truth.

The branch README, architecture, P7 recovery guide, registry and relevant PR descriptions were reviewed before selecting this follow-up. The latest repository-wide audit recorded **161 branches and 127 PRs** (105 open, 22 closed, 0 merged).

## Existing work and canonical ownership

| Responsibility | Existing work | Canonical disposition |
|---|---|---|
| Private provider-account inventory | [PR #98](https://github.com/Sohrabnazari/ai/pull/98) | One private inventory, opaque aliases, provenance and privacy controls |
| Provider-neutral entitlement snapshot/evaluator | [PR #93](https://github.com/Sohrabnazari/ai/pull/93) | Canonical P8 snapshot, capability vocabulary, freshness and eligibility |
| Claude-specific feature evidence | [PR #97](https://github.com/Sohrabnazari/ai/pull/97) | Explicit Claude feature mapping; supplementary to the inventory |
| Usage and recovery | [PR #81](https://github.com/Sohrabnazari/ai/pull/81) | Sole authority for usage, remaining allowance, pause/resume and recovery |
| Authentication probes | [PR #120](https://github.com/Sohrabnazari/ai/pull/120), [PR #117](https://github.com/Sohrabnazari/ai/pull/117), [PR #112](https://github.com/Sohrabnazari/ai/pull/112) | Reuse the existing Claude/Codex probes; they prove authentication only, not plan tier or quota |
| Private snapshot hardening | [PR #115](https://github.com/Sohrabnazari/ai/pull/115) | Reuse owner-only paths and no-overwrite safeguards |
| P9 dispatch evaluator | [PR #128](https://github.com/Sohrabnazari/ai/pull/128) and [PR #130](https://github.com/Sohrabnazari/ai/pull/130) | Keep P9 separate; #128 ports the evaluator to the P8 baseline, #130 adds role-specific model gates |
| Phase 13 account/capacity work | [PR #107](https://github.com/Sohrabnazari/ai/pull/107), [PR #110](https://github.com/Sohrabnazari/ai/pull/110), [PR #114](https://github.com/Sohrabnazari/ai/pull/114), [PR #105](https://github.com/Sohrabnazari/ai/pull/105), [PR #118](https://github.com/Sohrabnazari/ai/pull/118), [PR #129](https://github.com/Sohrabnazari/ai/pull/129) | These should consume the canonical P8 snapshot; do not add a second account store or infer concurrency from usage multipliers |

P8/Phase 12 has 14 open draft PRs in the current audit: **#90, #91, #93, #96, #97, #101, #104, #109, #112, #115, #122, #125, #128 and #130**. PR #98 is the upstream inventory source; PR #120 is the broader Phase 11 R3 auth-probe candidate. PR #111 is closed as superseded. The closed duplicate set is #88, #92, #100 and #111; related closed work includes #89, #103 and #106.

## Canonical projection added in Phase 3

The follow-up branch connects the selected source contracts with a one-way offline projection:

1. PR #98 inventory supplies the opaque account alias, provider, auth state/evidence, billing mode, plan tier/evidence and capability observations.
2. PR #97 supplies Claude-specific account-mode and per-feature evidence, joined only by the SHA-256 digest of the same opaque local alias.
3. PR #93 validates and evaluates the normalized provider-neutral P8 snapshot.
4. PR #81 remains the sole usage/recovery authority; the projection always writes usage as unknown and never copies the inventory usage summary.

Additional fail-closed rules:

- Free billing is represented as free, not as a paid subscription.
- Billing mode and authentication method are separate facts. Unknown or mismatched authentication cannot authorize subscription/API dispatch.
- Plan status stays unknown because the selected source contracts do not prove active/trial status.
- A premium tier label does not imply model access, context size, concurrency or remaining quota.
- Only explicitly mapped capabilities are projected; unknown future feature names are ignored.
- Unverified or expired feature evidence becomes unknown.
- Real account data, provider IDs, credentials, raw CLI output and usage exports are not added to Git.

See [the canonical projection guide](phase-12-p8-canonical-projection.md) for commands, mapping details and privacy boundaries.

## Five-phase P8 reconciliation plan

| Phase | Deliverable | State |
|---|---|---|
| 1 | Full branch/PR audit and duplicate inventory | Complete |
| 2 | Assign source-of-truth ownership and propose canonical stack | Complete |
| 3 | Connect inventory, P8 contract and Claude feature mapping | Implementation artifacts staged; CI/review pending |
| 4 | Consolidated validators, regression tests, CI and branch-conflict verification | Planned |
| 5 | Operator-run private account verification and supervised runtime tests | Planned |

**Progress: 2/5 complete (40%), 1/5 in progress (20%), 2/5 planned (40%).** Phase 3 has 3/3 source components connected in code, but 0/3 are accepted until CI and owner review succeed. Live account verification and supervised runtime evidence remain 0.

~~~mermaid
xychart-beta
  title "Phase 12 P8 reconciliation progress"
  x-axis ["Complete", "In progress", "Planned"]
  y-axis "Phases" 0 --> 5
  bar [2, 1, 2]
~~~

~~~mermaid
xychart-beta
  title "Phase 3 source integration"
  x-axis ["Private inventory", "P8 contract", "Claude mapping"]
  y-axis "Integrated components" 0 --> 1
  bar [1, 1, 1]
~~~

## Relationship to the wider roadmap

Phase 12 contains **9 milestones (P1–P9)**. The P8 reconciliation above is an internal five-phase implementation plan, not five extra platform milestones. P9 dispatch work remains in separate draft PRs #122/#128/#130. PR #128 is the selected P9 candidate on PR #93, but GitHub currently reports it as not mergeable and its own description reports 8 commits of base-branch divergence; do not treat it as ready to merge.

Phase 13 is the **13th numbered project workstream** and contains **6 work packages (U1–U6)**. PR #129 reports 6/6 work-package artifacts present but 0/6 accepted complete; its provider-source review covers 5/5 providers, while automatic official account/usage adapters remain 0/5. Its roadmap snapshot has 9 top-level tracks and 59 milestones, but that snapshot still counts Phase 12 as P1–P7 (7 milestones). The canonical Phase 12 P1–P9 stack has 9 milestones, so replacing the old 7-milestone Phase 12 segment adds two and yields an expected integrated total of 61. The seven AC capacity items are nested under U5, not additional global milestones. The P8 projection is an input to Phase 13 account/capacity reporting, not proof that live account or runtime validation has happened.

Capacity must remain evidence-based. Claude Max/Ultra usage multipliers are not concurrent-session entitlements. If a provider does not publish a concurrency limit, plan tier must not raise parallelism; runtime-tested, operator-approved and P7 usage caps govern concurrency.

## CI and verification

The consolidated Phase 12 account-entitlements workflow now compiles and tests:

- Phase 12 P8 reconciliation registry
- Phase 11 R3 provider inventory validator and privacy tests
- Provider-neutral P8 schema, policy and eligibility tests
- Claude-specific entitlement evidence tests
- Canonical projection tests, including alias matching, expiry, free billing, no usage copying and private output permissions
- Inherited P7 recovery-contract tests

The workflow has been added, but no passing run is claimed until GitHub Actions completes successfully. Earlier P7/P8 draft workflows had startup failures with zero jobs created; those attempts were neither code failures nor passing tests.

## Next steps after review

1. Review the canonical ownership and field mappings in this PR.
2. Require a successful consolidated CI run and resolve any branch conflicts.
3. Only after review, have the operator populate the private inventory and feature evidence locally.
4. Run supervised account/runtime verification; keep dispatch disabled until fresh auth, plan status, exact model capability and P7 usage evidence are all eligible.

No competing PR is merged or closed by this proposal.
