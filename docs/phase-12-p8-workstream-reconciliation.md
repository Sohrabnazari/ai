# Phase 12 P8 — account entitlement workstream reconciliation

**Status:** audit and consolidation proposal. No provider account is queried and no competing PR is merged or closed by this reconciliation.

## Why reconciliation is required

The repository now has several concurrent P8 drafts that solve substantially overlapping parts of account inventory, plan-tier evidence, local capture, entitlement evaluation and premium-aware routing. Continuing to add another account tool would create competing sources of truth.

The audit was performed against the P7 base branch `feat/phase-12-p7-usage-aware-recovery-2026-11-29`. Its README, ARCHITECTURE, P7 recovery guide, CI workflow and roadmap were read before selecting this coordination task.

At the audit snapshot:
- Latest scan: 138 branches and 106 pull-request records.
- P8 has seven open draft PR variants (#90, #91, #93, #96, #97, #101 and #104). PR #100 has since been closed.
- PR #98 separately implements the Phase 11 R3 private provider-account inventory.
- PR #92 was created during the audit, then closed without merging after the competing P8 work was discovered.
- The P9 entitlement dispatch evaluator already exists as branch `feat/phase-12-p9-entitlement-dispatch-evaluator-2026-11-29`; its tool, decision schema, policy and regression tests are present.
- Phase 13 now has follow-on PRs: #105 (subscription capacity), #106 (plan-aware report/Free-tier semantics), and #107 (local CLI and guided plan-tier capture). PR #103 was closed as superseded.

## Existing work and proposed ownership

| Work | Existing PR / branch | What it already covers | Proposed disposition |
|---|---|---|---|
| Private provider-account inventory | [PR #98](https://github.com/Sohrabnazari/ai/pull/98) | Local private inventory schema, offline template/validate/report CLI, provenance and privacy rules | Keep as the inventory-source candidate under Phase 11 R3 |
| Provider-neutral entitlement snapshot and evaluator | [PR #93](https://github.com/Sohrabnazari/ai/pull/93) | Account/plan/auth/billing/capability snapshot, selection policy, validator and dispatch decision evaluator | Preferred P8 contract/evaluator baseline, subject to review and diff comparison |
| Claude-specific per-feature entitlement evidence | [PR #97](https://github.com/Sohrabnazari/ai/pull/97) | Claude plan evidence, per-feature eligibility, freshness and fail-closed decisions | Candidate provider-specific mapping/adapter to integrate with the P8 baseline |
| Operator-attested local plan capture | [PR #91](https://github.com/Sohrabnazari/ai/pull/91) | Offline local capture, plan evidence and conservative single-session eligibility | Port only the useful capture behavior into the canonical inventory; do not keep a second account schema |
| Offline-first local capability policy | [PR #96](https://github.com/Sohrabnazari/ai/pull/96) | Local runtime detection and offline operation classification | Keep separate from subscription entitlement; do not merge its local-model policy into P8 |
| Offline account entitlement discovery | [PR #90](https://github.com/Sohrabnazari/ai/pull/90) | Another offline-first account snapshot/evaluator variant | Compare against #93; do not merge as a second evaluator |
| Entitlement-aware routing variant | [PR #100](https://github.com/Sohrabnazari/ai/pull/100) | Snapshot/policy/evaluator and P8 routing evidence | Closed; do not revive without a unique delta |\n| Provider-neutral entitlement v2 | [PR #104](https://github.com/Sohrabnazari/ai/pull/104) | Snapshot, explicit capability evidence, freshness and fail-closed evaluator | Compare against #93; consolidate, do not keep parallel contracts |
| Claude Ultra-specific preflight | [PR #101](https://github.com/Sohrabnazari/ai/pull/101) | Local Ultra plan/usage observation and conservative thresholds | Treat as an optional Claude profile, not a generic default; do not assume the user's plan is Ultra |
| Earlier account preflight draft | [PR #92](https://github.com/Sohrabnazari/ai/pull/92) | Generic local preflight and a Claude auth-method probe | Closed without merge as duplicate; its auth probe is a candidate enhancement only |
| Earlier plan-gating draft | [PR #88](https://github.com/Sohrabnazari/ai/pull/88) | Claude plan-aware gating | Closed; do not revive without a unique delta |
| Earlier R3 routing draft | [PR #89](https://github.com/Sohrabnazari/ai/pull/89) | Provider-neutral account entitlement routing | Closed; reuse its useful policy ideas through the canonical stack |\n| Earlier offline-first routing variant | [PR #100](https://github.com/Sohrabnazari/ai/pull/100) | Offline-first account entitlement routing | Closed; superseded by the consolidated P8 direction |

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

The ChatGPT account available to this ChatGPT session is Free. This does not reveal the user's Claude, Grok, Cursor or other provider plan. No provider account was queried as part of this audit. The repository must remain generic: do not commit personal plan values or assume premium entitlements. The local operator should verify each provider's account settings and usage surface before populating the private inventory.

Claude's documented `claude auth status --json` command reports authentication status and an `authMethod`; it does not report the plan tier or remaining usage. Any future auth probe must retain only allowlisted status fields, detect environment overrides by presence only, and leave plan/usage evidence as operator-confirmed or unknown. The separate Claude Usage page remains the source for account allowance.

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

## Updated audit counts\n\nThe latest scan after the additional draft PRs appeared found **138 branches and 106 PR records**. P8 currently has **7 open draft variants**, plus the separate Phase 11 R3 inventory PR #98. The P13 follow-ons now have open PRs #105, #106 and #107; the first report draft #103 is closed.\n\n## CI and verification status

The P8/P7 draft workflows inspected during this audit repeatedly ended in `startup_failure` with zero jobs created. This means no test steps ran; it is neither a code-level failure nor a passing test result. The consolidation gate must rerun CI successfully after the canonical branch is selected.

This reconciliation adds a registry validator only. It does not run account probes, login flows, provider API calls, model executions, account switching or paid operations.

## Next action after review

Select the canonical P8 baseline and confirm the ownership table. Then consolidate the inventory/evidence/evaluator into one dependency chain. Only after that should the account owner run a local, private account verification and authorize supervised runtime capability tests.

No other open PR is closed or merged by this proposal.
