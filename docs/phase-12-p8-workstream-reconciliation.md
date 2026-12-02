# Phase 12 P8 — account entitlement workstream reconciliation

**Status:** audit and consolidation proposal. No provider account is queried. PR #92 was closed during the first audit; PR #111 was later closed as a duplicate by the parallel cleanup. No PR is merged by this reconciliation.

## Why reconciliation is required

The repository now has several concurrent P8 drafts that solve substantially overlapping parts of account inventory, plan-tier evidence, local capture, entitlement evaluation and premium-aware routing. Continuing to add another account tool would create competing sources of truth.

The audit was performed against the P7 base branch `feat/phase-12-p7-usage-aware-recovery-2026-11-29`. Its README, ARCHITECTURE, P7 recovery guide, CI workflow and roadmap were read before selecting this coordination task.

At the audit snapshot:
- First scan: 138 branches and 106 pull-request records; follow-up scan: 158 branches and latest observed PR #128.
- P8 had seven open draft variants in the first scan (#90, #91, #93, #96, #97, #101 and #104). Follow-up scans found #111 (now closed as duplicate) and #112 (native Claude auth probe); the current open P8 baseline variants are #90, #91, #93, #96, #97, #101, #104 and #112 (8 total). PR #115 is a separate hardening follow-up stacked on #93.
- PR #98 separately implements the Phase 11 R3 private provider-account inventory.
- PR #92 was created during the audit, then closed without merging after the competing P8 work was discovered.
- P9 now has three open evaluator PRs: #122, #125 and #128. PR #128 is the current port onto canonical P8 and is the preferred candidate, but GitHub reports it 8 commits behind and `mergeable=false`; resolve that branch divergence before merge. #122 and #125 are competing alternatives.
- Phase 13 now has follow-on PRs: #105 (subscription capacity), #107 (local CLI and guided plan-tier capture), #110 (official provider source matrix), #114 (Free-tier eligibility), and #118 (capacity/freshness report). PRs #103 and #106 were closed as superseded. Phase 11 provider-probe follow-ups are #117 (Codex-only) and #120 (broader Claude/Codex).

## Existing work and proposed ownership

| Work | Existing PR / branch | What it already covers | Proposed disposition |
|---|---|---|---|
| Private provider-account inventory | [PR #98](https://github.com/Sohrabnazari/ai/pull/98) | Local private inventory schema, offline template/validate/report CLI, provenance and privacy rules | Keep as the inventory-source candidate under Phase 11 R3 |
| Provider-neutral entitlement snapshot and evaluator | [PR #93](https://github.com/Sohrabnazari/ai/pull/93) | Account/plan/auth/billing/capability snapshot, selection policy, validator and entitlement eligibility evaluation | Preferred P8 contract baseline, subject to review and diff comparison |
| Claude-specific per-feature entitlement evidence | [PR #97](https://github.com/Sohrabnazari/ai/pull/97) | Claude plan evidence, per-feature eligibility, freshness and fail-closed decisions | Candidate provider-specific mapping/adapter to integrate with the P8 baseline |
| Operator-attested local plan capture | [PR #91](https://github.com/Sohrabnazari/ai/pull/91) | Offline local capture, plan evidence and conservative single-session eligibility | Port only the useful capture behavior into the canonical inventory; do not keep a second account schema |
| Offline-first local capability policy | [PR #96](https://github.com/Sohrabnazari/ai/pull/96) | Local runtime detection and offline operation classification | Keep separate from subscription entitlement; do not merge its local-model policy into P8 |
| Offline account entitlement discovery | [PR #90](https://github.com/Sohrabnazari/ai/pull/90) | Another offline-first account snapshot/evaluator variant | Compare against #93; do not merge as a second evaluator |
| Entitlement-aware routing variant | [PR #100](https://github.com/Sohrabnazari/ai/pull/100) | Snapshot/policy/evaluator and P8 routing evidence | Closed; do not revive without a unique delta |
| Provider-neutral entitlement v2 | [PR #104](https://github.com/Sohrabnazari/ai/pull/104) | Snapshot, explicit capability evidence, freshness and fail-closed evaluator | Compare against #93; consolidate, do not keep parallel contracts |
| Claude Ultra-specific preflight | [PR #101](https://github.com/Sohrabnazari/ai/pull/101) | Local Ultra plan/usage observation and conservative thresholds | Treat as an optional Claude profile, not a generic default; do not assume the user's plan is Ultra |
| Earlier account preflight draft | [PR #92](https://github.com/Sohrabnazari/ai/pull/92) | Generic local preflight and a Claude auth-method probe | Closed without merge as duplicate; its auth probe is a candidate enhancement only |
| Offline-first tier-routing variant | [PR #111](https://github.com/Sohrabnazari/ai/pull/111) | Alternative account snapshot and task-class routing using plan tiers | Closed as duplicate; do not revive |
| Native Claude auth probe | [PR #112](https://github.com/Sohrabnazari/ai/pull/112) | Read-only `claude auth status`, env override presence check, local private capture of plan/usage/model observations | Unique provider-specific delta; stack on #93 or port only the probe/capture behavior |
| P8 snapshot CLI hardening | [PR #115](https://github.com/Sohrabnazari/ai/pull/115) | Private snapshot writer hardening stacked on #93 | Keep as a narrow P8 hardening follow-up |
| P9 canonical evaluator | [PR #128](https://github.com/Sohrabnazari/ai/pull/128) | P8-based deterministic evaluator, exact model/usage freshness, 26 tests | Preferred P9 candidate after rebase; currently 8 commits behind and not mergeable |
| P9 evaluator alternatives | [PR #122](https://github.com/Sohrabnazari/ai/pull/122), [PR #125](https://github.com/Sohrabnazari/ai/pull/125) | Competing evaluator variants; #125 adds advisor/worker model mapping | Compare unique deltas against #128; do not merge parallel evaluators |
| Phase 11 Codex preflight | [PR #117](https://github.com/Sohrabnazari/ai/pull/117) | Codex authentication preflight for the private R3 inventory | Compare with broader Claude/Codex probes in #120 |
| Phase 11 provider probes | [PR #120](https://github.com/Sohrabnazari/ai/pull/120) | Privacy-safe Claude/Codex auth probes and operator plan capture | Preferred broader provider-probe candidate; reuse #98 inventory |
| Phase 13 Free-tier eligibility | [PR #114](https://github.com/Sohrabnazari/ai/pull/114) | Free-tier eligibility handling | Keep as a provider-specific policy extension |
| Phase 13 capacity report | [PR #118](https://github.com/Sohrabnazari/ai/pull/118) | Capacity/freshness report stacked on #105 | Keep stacked on #105; preserve concurrency evidence requirements |
| Earlier plan-gating draft | [PR #88](https://github.com/Sohrabnazari/ai/pull/88) | Claude plan-aware gating | Closed; do not revive without a unique delta |
| Earlier R3 routing draft | [PR #89](https://github.com/Sohrabnazari/ai/pull/89) | Provider-neutral account entitlement routing | Closed related Phase 11 draft; reuse useful policy ideas through the canonical stack |


## Recommended canonical stack

Keep one owner per responsibility:

1. **Private inventory and account aliases — Phase 11 R3 / PR #98.** This is the only local inventory source. Real account data stays outside Git.
2. **Provider-neutral entitlement evidence and selection policy — Phase 12 P8 / PR #93.** A plan label is metadata, not proof of model, feature, quota or concurrency.
3. **Provider-specific capability evidence — integrate the useful Claude mapping from PR #97.** Other providers remain unknown until their documented account surfaces and exact capabilities are verified.
4. **Usage and recovery — PR #81 P7.** It remains the sole authority for remaining allowance, pause/resume and recovery decisions. Do not add another usage ledger.
5. **Routing and budgets — existing Phase 11 provider routing / PR #50 and usage ledger / PR #26.** P8 supplies evidence; it does not create another router or billing ledger.
6. **Dispatch evaluation — existing P9 branch.** Reuse the deterministic decision evaluator after its dependency and diff are checked; do not implement another dispatch evaluator in P8.

### Hard rules

- Discover only accounts the operator explicitly configured.
- Never store credentials, emails, raw account IDs, cookies, tokens, payment data, browser state or private usage exports in this public repository.
- Do not infer plan tier from CLI version, auth method, account name, or the user's ChatGPT plan.
- Do not infer model availability, context size, concurrency, remaining quota or reset time from a premium label.
- Prefer an eligible existing subscription only after fresh authentication, exact capability evidence, project/task authorization and the P7 usage gate.
- API billing remains separate and disabled by default; no silent API fallback, quota pooling, account rotation, identity switching or automatic upgrade.
- Unknown/stale evidence pauses for human review.

## Account-specific boundary

No provider account was queried as part of this audit. The GitHub integration does not expose local Claude, Codex, Grok, Gemini or Cursor account tiers; the current ChatGPT session plan is not a linked provider-account inventory. The repository must remain generic: do not commit personal plan values or assume premium entitlements. The local operator should verify each provider's account settings and usage surface before populating the private inventory.

PR #112 implements Claude's documented read-only `claude auth status` probe. It reports authentication status and an `authMethod`; it does not report the plan tier or remaining usage. The probe retains only allowlisted status fields, detects environment overrides by presence only, and leaves plan/usage evidence as operator-observed or unknown. Only `authMethod=claude.ai` is classified as subscription authentication; `oauth_token` is ambiguous because the CLI also supports Console/API billing. Manually transcribed `/usage` must not be labelled authoritative or authorize unattended dispatch. The separate Claude Usage page remains the source for account allowance.

## Five-phase consolidation plan

| Phase | Deliverable | State |
|---|---|---|
| 1 | Full branch/PR audit and duplicate inventory | Complete |
| 2 | Assign source-of-truth ownership and propose canonical stack | Complete in this reconciliation PR |
| 3 | Consolidate #98 inventory, #93 entitlement evaluator and #97 provider mapping | Planned; requires review/selection |
| 4 | Run consolidated validators, regression tests and CI; resolve branch conflicts | Planned; GitHub Actions startup failures currently block evidence |
| 5 | Operator-run private account verification and supervised runtime capability tests | Planned; requires local workstation/account owner |

**Progress: 2/5 phases (40% by phase count).** This is reconciliation-artifact progress, not account/runtime readiness. Live account verification remains **0** until the operator runs a local preflight.

```mermaid
xychart-beta
  title "Phase 12 P8 consolidation phases"
  x-axis ["Complete", "Planned"]
  y-axis "Phases" 0 --> 5
  bar [2, 3]
```

## Updated audit counts

The initial scan recorded 138 branches and 106 PR records; the follow-up scan recorded 158 branches and observed PR #128. Current open P8 baseline variants are **#90, #91, #93, #96, #97, #101, #104 and #112 (8 total)**, plus hardening follow-up #115 and Phase 11 R3 inventory #98. P13 follow-ons are #105, #107, #110, #114 and #118; #103 and #106 are closed. Phase 11 provider probes #117 and #120 extend #98.

## Phase 13 roadmap dependency drift

The Phase 13 account-entitlement base branch `feat/phase-13-account-entitlement-discovery-routing-2026-11-29` has its own README and roadmap, but that snapshot still counts Phase 12 as **P1–P7 (7 milestones)** and reports **59 total milestones**. The canonical P8+P9 branch updates Phase 12 to **P1–P9 (9 milestones)** and reports **55 milestones before Phase 13 is added**.

Therefore, after the P8+P9 baseline and the six U1–U6 Phase 13 milestones are combined, the expected integrated total is **61**, not 59, because the canonical Phase 12 stack now includes both P8 and P9. PRs #105, #107, #110, #114 and #118 are still based on P7/Phase 13 branches with the older P12 count. They should be rebased/stacked on the reviewed P8 baseline and their README, registry, charts and CI references reconciled before merge. Do not treat the 59-milestone Phase 13 snapshot as current after P8 is accepted.

## CI and verification status

The P8/P7 draft workflows inspected during this audit repeatedly ended in `startup_failure` with zero jobs created. This means no test steps ran; it is neither a code-level failure nor a passing test result. The consolidation gate must rerun CI successfully after the canonical branch is selected.

This reconciliation adds a registry validator only. It does not run account probes, login flows, provider API calls, model executions, account switching or paid operations.

## Next action after review

Select the canonical P8 baseline and confirm the ownership table. Then consolidate the inventory/evidence/evaluator into one dependency chain. Only after that should the account owner run a local, private account verification and authorize supervised runtime capability tests.

No PR is merged by this proposal. PR #111 was closed as a duplicate during the parallel cleanup.


## Additional Phase 13 review gate

PR #105 is the existing premium-aware capacity implementation, so no duplicate capacity branch is needed. However, its `provider_tier_max_sessions` input must be backed by an explicit provider-published concurrency entitlement. Claude Max's 5x and Ultra's 10x multipliers describe usage allowance, **not concurrent session limits**. If no provider concurrency limit is published, tier must not raise parallelism; use tier only to inform sequential workload budget/batching while runtime-tested, operator and P7 usage caps govern concurrency.

PR #105 also introduces a second `subscription-account-snapshot` contract. It should consume the Phase 11 R3 inventory from #98 and the P8 entitlement evidence from #93, or provide a documented adapter, rather than create another canonical account store. PR #107's local CLI inventory should follow the same source-of-truth boundary. PR #110's provider source matrix is useful evidence: no undocumented consumer account API should be assumed.
