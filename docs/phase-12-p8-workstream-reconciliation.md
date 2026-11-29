# Phase 12 P8 — account entitlement workstream reconciliation

**Status:** audit and consolidation proposal. No provider account is queried. Only our own duplicate PR #92 was closed; no other competing PR is merged or closed by this reconciliation.

## Why reconciliation is required

The repository now has several concurrent P8 drafts that solve substantially overlapping parts of account inventory, plan-tier evidence, local capture, entitlement evaluation and premium-aware routing. Continuing to add another account tool would create competing sources of truth.

The audit was performed against the P7 base branch `feat/phase-12-p7-usage-aware-recovery-2026-11-29`. Its README, ARCHITECTURE, P7 recovery guide, CI workflow and roadmap were read before selecting this coordination task.

At the audit snapshot:
- Latest scan: 138 branches and 106 pull-request records.
- P8 had seven open draft variants in the first scan (#90, #91, #93, #96, #97, #101 and #104). A follow-up scan found #111 (offline-first routing variant) and #112 (native Claude auth probe), bringing the open P8 count to nine.
- PR #98 separately implements the Phase 11 R3 private provider-account inventory.
- PR #92 was created during the audit, then closed without merging after the competing P8 work was discovered.
- The P9 entitlement dispatch evaluator already exists as branch `feat/phase-12-p9-entitlement-dispatch-evaluator-2026-11-29`; its tool, decision schema, policy and regression tests are present. Its branch must be checked against the selected P8 contract before it is opened as a PR.
- Phase 13 now has follow-on PRs: #105 (subscription capacity), #107 (local CLI and guided plan-tier capture), and #110 (official provider source matrix). PRs #103 and #106 were closed as superseded.

## Existing work and proposed ownership

| Work | Existing PR / branch | What it already covers | Proposed disposition |
|---|---|---|---|
| Private provider-account inventory | [PR #98](https://github.com/Sohrabnazari/ai/pull/98) | Local private inventory schema, offline template/validate/report CLI, provenance and privacy rules | Keep as the inventory-source candidate under Phase 11 R3 |
| Provider-neutral entitlement snapshot and evaluator | [PR #93](https://github.com/Sohrabnazari/ai/pull/93) | Account/plan/auth/billing/capability snapshot, selection policy, validator and entitlement eligibility evaluation | Preferred P8 contract baseline, subject to review and diff comparison |
| Claude-specific per-feature entitlement evidence | [PR #97](https://github.com/Sohrabnazari/ai/pull/97) | Claude plan evidence, per-feature eligibility, freshness and fail-closed decisions | Candidate provider-specific mapping/adapter to integrate with the P8 baseline |
| Operator-attested local plan capture | [PR #91](https://github.com/Sohrabnazari/ai/pull/91) | Offline local capture, plan evidence and conservative single-session eligibility | Port only the useful capture behavior into the canonical inventory; do not keep a second account schema |
| Offline-first local capability policy | [PR #96](https://github.com/Sohrabnazari/ai/pull/96) | Local runtime detection and offline operation classification | Keep separate from subscription entitlement; do not merge its local-model policy into P8 |
| Offline account entitlement discovery | [PR #90](https://github.com/Sohrabnazari/ai/pull/90) | Another offline-first account snapshot/evaluator variant | Compare against #93; do not merge as a second evaluator |
| Entitlement-aware routing variant | [PR #100](https://github.com/Sohrabnazari/ai/pull/100) | Snapshot/policy/evaluator and P8 routing evidence | Closed; do not revive without a unique delta |\n| Provider-neutral entitlement v2 | [PR #104](https://github.com/Sohrabnazari/ai/pull/104) | Snapshot, explicit capability evidence, freshness and fail-closed evaluator | Compare against #93; consolidate, do not keep parallel contracts |
| Claude Ultra-specific preflight | [PR #101](https://github.com/Sohrabnazari/ai/pull/101) | Local Ultra plan/usage observation and conservative thresholds | Treat as an optional Claude profile, not a generic default; do not assume the user's plan is Ultra |
| Earlier account preflight draft | [PR #92](https://github.com/Sohrabnazari/ai/pull/92) | Generic local preflight and a Claude auth-method probe | Closed without merge as duplicate; its auth probe is a candidate enhancement only |
| Offline-first tier-routing variant | [PR #111](https://github.com/Sohrabnazari/ai/pull/111) | Alternative account snapshot and task-class routing using plan tiers | Compare against #93; do not keep a parallel entitlement evaluator |
| Native Claude auth probe | [PR #112](https://github.com/Sohrabnazari/ai/pull/112) | Read-only `claude auth status`, env override presence check, local private capture of plan/usage/model observations | Unique provider-specific delta; stack on #93 or port only the probe/capture behavior |
| Earlier plan-gating draft | [PR #88](https://github.com/Sohrabnazari/ai/pull/88) | Claude plan-aware gating | Closed; do not revive without a unique delta |
| Earlier R3 routing draft | [PR #89](https://github.com/Sohrabnazari/ai/pull/89) | Provider-neutral account entitlement routing | Closed related Phase 11 draft; reuse useful policy ideas through the canonical stack |\n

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

PR #120 is the broader privacy-safe Claude/Codex authentication-probe candidate; PR #117 adds Codex authentication preflight, while PR #112 covers native Claude account discovery and guided capture. Reuse the probe implementation rather than adding another auth adapter. These probes establish authentication only: they do not establish plan tier, model entitlement or remaining usage. Manually transcribed `/usage` must not be labelled authoritative or authorize unattended dispatch. The provider Usage page remains the usage source.

## Five-phase consolidation plan

| Phase | Deliverable | State |
|---|---|---|
| 1 | Full branch/PR audit and duplicate inventory | Complete |
| 2 | Assign source-of-truth ownership and propose canonical stack | Complete in this reconciliation PR |
| 3 | Consolidate #98 inventory, #93 entitlement evaluator and #97 provider mapping | In progress; canonical projection implemented in follow-up branch, CI/review pending |
| 4 | Run consolidated validators, regression tests and CI; resolve branch conflicts | Planned; consolidated workflow added, successful run pending |
| 5 | Operator-run private account verification and supervised runtime capability tests | Planned; requires local workstation/account owner |

**Progress: 2/5 phases complete (40%), 1/5 in progress (20%), and 2/5 planned (40%).** Phase 3 now connects the canonical inventory, provider-neutral contract and Claude feature evidence in code; its 3/3 source artifacts are staged, but 0/3 are accepted until CI and owner review succeed. This is reconciliation-artifact progress, not account/runtime readiness. Live account verification remains **0** until the operator runs a local preflight.

```mermaid
xychart-beta
  title "Phase 12 P8 consolidation phases"
  x-axis ["Complete", "In progress", "Planned"]
  y-axis "Phases" 0 --> 5
  bar [2, 1, 2]
```

## Updated audit counts\n\nThe latest full rescan records **160 branches and 127 PRs** (105 open, 22 closed, 0 merged). P8/Phase 12 open draft PRs include **#90, #91, #93, #96, #97, #101, #104, #109, #112, #115, #122, #125, #128 and #130 (14)**. PR #98 remains the Phase 11 R3 inventory source; PR #120 is the broader Claude/Codex auth-probe candidate. PR #111 is closed as superseded. Phase 13 follow-ons include #105, #107, #110, #114, #118 and #129; #103 and #106 are closed.\n\n## Phase 3 implementation

The follow-up branch adds a one-way, offline projection from the PR #98 private inventory and PR #97 Claude feature evidence into the PR #93 provider-neutral P8 snapshot. It keeps the source inventory as the only account store and does not duplicate usage accounting.

- Free billing mode is represented explicitly as free, not as a paid subscription.
- Billing mode and authentication method are separate fields; unknown/mismatched authentication cannot authorize subscription or API dispatch.
- Plan status remains unknown because the selected source contracts do not prove active/trial status.
- Unknown future feature names are ignored; unverified/expired evidence remains unknown.
- Inventory usage is never copied; P7 remains the sole usage authority.
- Synthetic fixtures and a consolidated CI workflow cover inventory validation, Claude evidence, P8 eligibility and projection behavior.

See [the canonical projection guide](phase-12-p8-canonical-projection.md) for the mapping contract and local commands.

## CI and verification status

The P8/P7 draft workflows inspected during this audit repeatedly ended in `startup_failure` with zero jobs created. This means no test steps ran; it is neither a code-level failure nor a passing test result. The consolidation gate must rerun CI successfully after the canonical branch is selected.

This reconciliation adds a registry validator only. It does not run account probes, login flows, provider API calls, model executions, account switching or paid operations.

## Next action after review

Select the canonical P8 baseline and confirm the ownership table. Then consolidate the inventory/evidence/evaluator into one dependency chain. Only after that should the account owner run a local, private account verification and authorize supervised runtime capability tests.

No other open PR is closed or merged by this proposal.


## Additional Phase 13 review gate

PR #105 is the existing premium-aware capacity implementation, so no duplicate capacity branch is needed. However, its `provider_tier_max_sessions` input must be backed by an explicit provider-published concurrency entitlement. Claude Max's 5x and Ultra's 10x multipliers describe usage allowance, **not concurrent session limits**. If no provider concurrency limit is published, tier must not raise parallelism; use tier only to inform sequential workload budget/batching while runtime-tested, operator and P7 usage caps govern concurrency.

PR #105/#118 capacity snapshots should consume the Phase 11 R3 inventory from #98 and P8 entitlement evidence from #93 through the canonical projection, rather than create another canonical account store. PR #107's local CLI inventory should follow the same source-of-truth boundary. PR #110's provider source matrix is useful evidence: no undocumented consumer account API should be assumed. PR #129 reconciles the Phase 13 U1–U6 workstreams but does not replace this Phase 12 P8 projection.
