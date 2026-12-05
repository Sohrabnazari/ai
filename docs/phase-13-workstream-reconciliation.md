# Phase 13 — account entitlement workstream reconciliation

## Purpose

Reconcile the competing Phase 13 account-discovery, source-research, and capacity branches without creating another inventory, entitlement evaluator, usage ledger, or provider router.

The canonical Phase 13 structure remains **six work packages (Q1–Q6)**. Capacity work AC1–AC7 is a subordinate breakdown of Q5, not seven additional global milestones. The machine-readable platform roadmap currently has **9 top-level tracks and 59 milestones**.

## Repository audit snapshot

> Historical note (2026-12-05): the snapshot below, and the 9-track / 59-milestone roadmap figures above, were observed on 2026-11-29 and are intentionally left unchanged. They are recorded in `registry/phase-13-workstreams.json` (`audit_snapshot`, `roadmap_snapshot`) and are no longer the live state: the live `registry/platform-roadmap.json` has since grown well beyond that and many PRs have merged. `tests/platform/validate_phase13_workstreams.py` checks the snapshots for internal consistency only, and checks the live roadmap through invariants (unique track ids, non-empty tracks, `state_counts` equal to the actual item states). The "27 in progress" figure in this document's snapshot paragraph differed from the registry's 28; the registry value is the recorded one.

The latest full rescan after PR #129 was created enumerated **160 branches and 126 pull requests** (including this branch and PR):

| Repository item | Count |
|---|---:|
| Branches | 160 |
| Pull requests | 126 |
| Open PRs | 104 |
| Closed PRs | 22 |
| Merged PRs | 0 |
| Phase 13 canonical work packages | 6 |
| Phase 13 packages with artifacts | 6/6 |
| Phase 13 accepted-complete packages | 0/6 |

The roadmap registry counts 9 top-level tracks and 59 milestones. Its current state distribution is 1 merged, 6 draft PR, 27 in progress, and 25 planned. The seven AC capacity work items are nested under Q5 and are not added to that total.

## Canonical Phase 13 work packages

| ID | Responsibility | Existing implementation | Reconciliation decision |
|---|---|---|---|
| Q1 | Privacy-safe account inventory | P13 foundation; P8 PR #93; capacity PR #105 | P8 #93 owns account/plan/auth provenance. Capacity snapshots must extend/reference it. |
| Q2 | Plan tier and subscription state | PR #107 generic guided capture; PR #112 Claude-native capture | Keep operator-observed plan label, state, source, confidence, and timestamp. Never infer from an installed CLI. |
| Q3 | Model/feature entitlement | PR #93, #97, #107, #112 | Keep exact model/feature evidence separate from plan tier. |
| Q4 | Official provider account/quota sources | PR #110 | Source review covers five provider products. Automatic machine adapters remain 0/5; manual UI capture only. |
| Q5 | Fail-closed account/dispatch eligibility and capacity | P8 #93; P7 #81; capacity PR #105; Free-tier PR #114 | P7 remains usage authority; P8 owns canonical entitlement evidence; #105 extends capacity after schema alignment. |
| Q6 | Local inventory, CLI discovery, and guided plan capture | PR #107, #112, #114 | #107 is generic local capture; #112 adds Claude-native auth evidence; #114 fixes Free-tier semantics. |

All six packages now have at least one artifact. That is **artifact coverage**, not acceptance or runtime readiness: **0/6 are accepted complete**.

## Pull-request and branch crosswalk

| PR / branch | Scope | State | Action |
|---|---|---|---|
| PR #93 | Canonical provider-neutral P8 account/plan/auth snapshot | Open | Review as the shared entitlement source |
| PR #97 | Claude-specific per-feature evidence | Open | Port unique evidence mapping into the canonical schema |
| PR #105 | Seven AC capacity work items and calculator | Open | Align its parallel snapshot with P8 #93 before merge |
| PR #118 | AC7 all-account capacity report and freshness gates | Open; stacked on #105 | Keep as the report/freshness extension; align to P8 schema |
| PR #107 | Generic provider CLI doctor and guided plan/model capture | Open | Keep as Q6 baseline; quota remains unknown |
| PR #109 | P8 ownership reconciliation | Open | Use its P8/P7 ownership boundary |
| PR #110 | Official source matrix for five providers | Open | Keep as Q4 source-research baseline |
| PR #112 | Claude-native auth probe and guided capture | Open | Keep as a provider-specific extension of P8 #93 |
| PR #114 | Verified Free-tier account eligibility | Open | Keep stacked on #107; dispatch still needs authoritative quota |
| PR #103 / #106 | Earlier account-tier report variants | Closed | Superseded by #107; do not revive |

### Unsubmitted branches with unique deltas

- feat/phase-13-account-capacity-report-freshness-2026-11-29 adds multi-account reporting, future/stale evidence rejection, and private 0600 report output. Port its unique changes into #105 after schema ownership is settled.
- feat/phase-13-account-capacity-scaling-p8-stack-2026-11-29 binds a synthetic capacity decision fixture to the canonical P8 snapshot. Port the fixture/test into #105 rather than maintaining a second snapshot.
- feat/provider-account-evidence-source-catalog-2026-11-29 contains an alternative five-provider source catalog and provider-adapter schema. Compare for unique source facts, then fold those into #110; do not create another source registry.

The former capacity-report-freshness branch is now submitted as PR #118, stacked on PR #105.

The P13 capacity branch uses AC1–AC7 labels. Treat them as nested Q5 work items, not a competing seven-subphase Phase 13 taxonomy. This resolves the 59-versus-60 milestone discrepancy across the draft descriptions.

## Capacity subtrack (AC1–AC7)

| AC item | Scope | Artifact evidence |
|---|---|---|
| AC1 | Account inventory | Present |
| AC2 | Tier provenance | Present |
| AC3 | Usage-window reconciliation | Present |
| AC4 | Runtime capacity evidence | Contract present; live probe absent |
| AC5 | Capacity calculator | Present in #105 |
| AC6 | Controlled scaling | Policy/tests present; live canaries absent |
| AC7 | Multi-account report and CI | Present across #105 and the report/freshness branch |

**Capacity artifact coverage: 7/7. Accepted complete: 0/7. Live account probes: 0. Runtime capacity verifications: 0.** AC1–AC7 remain subordinate to Q5 and do not increase the global milestone count.

~~~mermaid
xychart-beta
  title "Phase 13 canonical artifact coverage"
  x-axis ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6"]
  y-axis "Artifact present (%)" 0 --> 100
  bar [100, 100, 100, 100, 100, 100]
~~~

~~~mermaid
xychart-beta
  title "Q4 provider adapter verification"
  x-axis ["OpenAI", "Anthropic", "xAI", "Cursor", "Google"]
  y-axis "Verified adapters" 0 --> 1
  bar [0, 0, 0, 0, 0]
~~~

~~~mermaid
xychart-beta
  title "Canonical roadmap milestone states"
  x-axis ["Merged", "Draft PR", "In progress", "Planned"]
  y-axis "Milestones" 0 --> 27
  bar [1, 6, 27, 25]
~~~

Artifact presence is not evidence of a connected account, authoritative quota, live dispatch, or production readiness.

## Provider-source status and account-tier boundary

PR #110 reviews official account/usage surfaces for OpenAI/ChatGPT, Anthropic/Claude, xAI/Grok, Cursor, and Google/Gemini. The reviewed documentation supports operator-visible account surfaces, but it does not establish supported public consumer account APIs for automated plan/quota reads. Current adapter status is **manual UI / operator-run CLI only; 0/5 automatic adapters verified**.

PR #107 records operator-observed plan labels and model names but deliberately leaves quota unknown. PR #112 adds Claude-native auth status and guided evidence capture; auth status does not prove plan tier, model access, or remaining quota. PR #114 allows a verified Free plan to be account-eligible without a paid subscription, but dispatch remains blocked without fresh authoritative available quota.

No account tier from this ChatGPT session or any other personal provider account is committed to this public repository. Real account snapshots remain local-private. Unknown/stale quota blocks dispatch. No browser-cookie scraping, undocumented endpoints, credential extraction, account switching, quota pooling, API fallback, or automatic upgrades are permitted.

## Dependency order and next work

~~~mermaid
flowchart TD
  P8["P8 PR #93: canonical account and plan evidence"]
  P7["P7 PR #81: authoritative usage and pause gate"]
  Q4["Q4 PR #110: official source matrix"]
  Q6["Q6 PR #107 / #112: local guided capture"]
  Q5["Q5 PR #105: capacity and dispatch decisions"]
  R["Port report/freshness and P8-compatible fixture branches"]
  H["AI Coding Hub: live provider adapters and runtime enforcement"]
  P8 --> Q5
  P7 --> Q5
  Q4 --> H
  Q6 --> H
  Q5 --> R
  R --> H
~~~

1. Review P8 #93 as the canonical account/plan/auth source and retain P7 #81 as the authoritative usage gate.
2. Align PR #105's capacity snapshot with P8 #93; port the P8-compatible fixture and unique report/freshness changes from the unsubmitted branches.
3. Keep #110 as the Q4 source matrix. Do not implement automatic adapters until a provider documents and permits a supported consumer account interface.
4. Review #107/#114 for generic local capture and Free-tier semantics; review #112 for Claude-native discovery.
5. Run guided account capture on the operator workstation only after explicit approval. Keep populated snapshots outside Git.
6. Implement live account adapters, secure storage, and dispatch integration only in the separate AI Coding Hub runtime repository.

## Phase and progress summary

- Numbered project workstreams: Phase 13 is the 13th workstream.
- Canonical Phase 13 work packages: **6 (Q1–Q6)**.
- Work packages with artifacts: **6/6 (100%)**.
- Accepted-complete work packages: **0/6 (0%)**.
- Q4 official source reviews: **5/5**; automatic adapters: **0/5**.
- Capacity subtrack: **7/7 artifacts**, **0/7 accepted**, **0 live runtime verifications**.
- Real account records committed: **0**; live dispatches: **0**.
- Canonical global roadmap: **9 top-level tracks, 59 milestones**.

The next meaningful acceptance gate is not another schema or report. It is operator-reviewed local account evidence followed by a supported, terms-compliant adapter in the AI Coding Hub runtime.
