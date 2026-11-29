# Phase 12 P8 — account entitlement workstream reconciliation

**Status:** audit and consolidation proposal. No provider account is queried. Only our own duplicate PR #92 was closed; no other competing PR is merged or closed by this reconciliation.

## Why reconciliation is required

The repository now has several concurrent P8 drafts that solve substantially overlapping parts of account inventory, plan-tier evidence, local capture, entitlement evaluation and premium-aware routing. Continuing to add another account tool would create competing sources of truth.

The audit was performed against the P7 base branch `feat/phase-12-p7-usage-aware-recovery-2026-11-29`. Its README, ARCHITECTURE, P7 recovery guide, CI workflow and roadmap were read before selecting this coordination task.

At the audit snapshot:
- Latest scan: 140 branches and 106 pull-request records (91 open, 15 closed, 0 merged).
- P8 has seven open draft PR variants (#90, #91, #93, #96, #97, #101 and #104). PR #100 has since been closed.
- PR #98 separately implements the Phase 11 R3 private provider-account inventory.
- PR #92 was created during the audit, then closed without merging after the competing P8 work was discovered.
- The P9 entitlement dispatch evaluator already exists as branch `feat/phase-12-p9-entitlement-dispatch-evaluator-2026-11-29`; its tool, decision schema, policy and regression tests are present.
- Phase 13 now has follow-on PRs: #105 (subscription capacity) and #107 (local CLI and guided plan-tier capture). PR #106 and PR #103 are closed as superseded report drafts.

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
| Earlier plan-gating draft | [PR #88](https://github.com/Sohrabnazari/ai/pull/88) | Claude plan-aware gating | Closed; do not revive without a unique delta |
| Earlier R3 routing draft | [PR #89](https://github.com/Sohrabnazari/ai/pull/89) | Provider-neutral account entitlement routing | Closed related Phase 11 draft; reuse useful policy ideas through the canonical stack |


## Phase 13 follow-on work

| Work | PR | Boundary |
|---|---:|---|
| Local CLI presence discovery and guided plan-tier capture | [#107](https://github.com/Sohrabnazari/ai/pull/107) | U6 extension; records operator-confirmed plan labels and leaves quota unknown until separately observed |
| Subscription account capacity and controlled scale-up | [#105](https://github.com/Sohrabnazari/ai/pull/105) | Consumes entitlement, usage, runtime and operator caps; does not own account inventory |
| Superseded plan-aware report draft | [#106](https://github.com/Sohrabnazari/ai/pull/106) | Closed; do not duplicate its report work |

PR #99 is a separate social-platform growth planner, not provider coding-account entitlement work.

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

## Provider account evidence source map

The provider evidence source catalog is added in this branch: [provider account and usage evidence sources](provider-account-evidence-sources.md). It documents official plan and usage UI surfaces for OpenAI, Anthropic, xAI, Cursor, and Google, and distinguishes Claude's auth-only CLI status from plan/usage evidence.

| Evidence coverage | Current state |
|---|---:|
| Providers with documented plan UI | 5/5 |
| Providers with documented usage UI | 5/5 |
| Documented CLI probes for account data | 0/5 |
| Documented CLI auth-only probe | 1/5 (Claude) |
| Live provider accounts inspected | 0 |

The catalog is documentation and validation only. It does not scrape provider pages, call private endpoints, or query accounts. Provider adapters remain blocked until a documented, terms-compliant interface exposes the required fields.

## Five-phase consolidation plan

| Phase | Deliverable | State |
|---|---|---|
| 1 | Full branch/PR audit and duplicate inventory | Complete |
| 2 | Assign source-of-truth ownership and propose canonical stack | Complete in this reconciliation PR |
| 3 | Consolidate #98 inventory, #93 entitlement evaluator, #97 provider mapping and official evidence sources | In progress; source catalog added, canonical schema consolidation still requires review |
| 4 | Run consolidated validators, regression tests and CI; resolve branch conflicts | Planned; GitHub Actions startup failures currently block evidence |
| 5 | Operator-run private account verification and supervised runtime capability tests | Planned; requires local workstation/account owner |

**Progress: 2/5 phases complete (40%), 1/5 in progress (20%), 2/5 planned (40%).** This is reconciliation-artifact progress, not account/runtime readiness. Official UI source mapping covers 5/5 providers; live account verification remains **0** until the operator runs a local preflight.

```mermaid
xychart-beta
  title "Phase 12 P8 consolidation phases"
  x-axis ["Complete", "In progress", "Planned"]
  y-axis "Phases" 0 --> 5
  bar [2, 1, 2]
```

## Updated audit counts

The latest full scan found **140 branches and 106 pull-request records** (91 open, 15 closed, 0 merged). P8 has **7 open draft variants**, plus the separate Phase 11 R3 inventory PR #98. The P13 follow-ons #105 and #107 are open; report drafts #106 and #103 are closed.

## CI and verification status

The P8/P7 draft workflows inspected during this audit repeatedly ended in `startup_failure` with zero jobs created. This means no test steps ran; it is neither a code-level failure nor a passing test result. The consolidation gate must rerun CI successfully after the canonical branch is selected.

This reconciliation adds validators for the ownership map and official provider evidence-source catalog. It does not run account probes, login flows, provider API calls, model executions, account switching or paid operations.

## Next action after review

Select the canonical P8 baseline and confirm the ownership table. Then consolidate the inventory/evidence/evaluator into one dependency chain. Only after that should the account owner run a local, private account verification and authorize supervised runtime capability tests. Do not implement adapters from UI observations alone; require documented machine interfaces.

No other open PR is closed or merged by this proposal.
