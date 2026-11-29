# Phase 11 — Adaptive Provider Routing & Cross-Provider Handoff plan

## Objective

Add provider-independent routing and handoff contracts. Start with Claude Code native-subscription authentication and allow new providers to be registered later without rewriting the orchestrator.

Phase 11 extends Agent Intelligence (A1–A8) and Remote AI Hub (H0–H6); it does not replace or renumber them. This repository ships contracts, schemas, fixtures, documentation, and validators. Live execution remains in the separate AI Coding Hub.

## Eight delivery stages

| Stage | Scope | Deliverables | Exit gate | State |
|---|---|---|---|---|
| R1 | Adapter and capability contracts | Adapter lifecycle, provider registry, routing policy, usage and handoff schemas | Contracts/fixtures validate; auth and billing are explicit | In progress |
| R2 | Task classification and intelligent routing | Task taxonomy, risk/complexity classification, hard gates, candidate scoring | Golden cases select only eligible candidates and explain decisions | Planned |
| R3 | Subscription-aware auth, usage, and budgets | Account-entitlement snapshot, plan-tier provenance, model-access evidence, authoritative usage windows, offline local inspection and eligibility preflight | Unknown/stale evidence requires human review; no quota inference, account switching, or silent billing change | In progress |
| R4 | Skill and context routing | Skill retrieval, context compilation, token budgets, provenance | Reproducible scoped context with measurable omissions | Planned |
| R5 | Execution orchestration and escalation | Provider-neutral run lifecycle, retries, verification, review/approval gates | One-provider vertical slice completes with immutable evidence | Planned |
| R6 | Checkpointed cross-provider handoff | Pause/cancel, Git checkpoint, patch manifest, exclusive worktree ownership | Provider resumes from a verified checkpoint without concurrent writers | Planned |
| R7 | Evaluation and adaptive optimization | Golden tasks, quality/usage/latency telemetry, regression/handoff metrics | Reproducible baseline and evidence-backed policy comparison | Planned |
| R8 | Dynamic provider onboarding and operator controls | Adapter discovery, auth, compatibility gate, registry reload, enable/disable | Second provider added without orchestrator changes | Planned |

### Dependency graph

~~~mermaid
flowchart TD
  R1[R1 Adapter contracts] --> R2[R2 Task routing]
  R1 --> R3[R3 Subscription and budgets]
  R2 --> R4[R4 Skills and context]
  R2 --> R5[R5 Execution orchestration]
  R3 --> R5
  R4 --> R5
  R5 --> R6[R6 Provider handoff]
  R2 --> R7[R7 Evaluation]
  R3 --> R7
  R4 --> R7
  R5 --> R7
  R6 --> R7
  R7 --> R8[R8 Dynamic onboarding]
~~~

Platform dependencies: R1 consumes H0 execution evidence and A6 compatibility metadata; R2/R4 consume A2 profiles, A4 context contracts, and A5 workflows; R3/R5/R6 are Hub H1–H4 runtime work; R7 consumes A7 evaluation; R8 integrates with Hub H5/H6.

## R1 contract foundation

This PR adds:
- JSON Schema Draft 2020-12 contracts for adapter registrations, routing policy, usage events, and handoff packages.
- A registry with Claude Code enabled using native subscription authentication.
- Codex CLI, Gemini CLI, Grok Build, and Cursor Agent registered but disabled.
- Zero-USD external API spend ceiling and explicit approval for paid fallback.
- Fixtures, a standard-library validator, and CI wiring.

R1 remains in progress until CI passes and the contract is reviewed. No live provider behavior is claimed.

## Routing invariants

1. Provider/model IDs are execution metadata; roles and task state remain provider-neutral.
2. Eligibility gates run before candidate scoring.
3. Authentication and billing modes are explicit and immutable per run.
4. Claude native subscription is not converted to API billing or routed through an unapproved gateway.
5. Optional paid providers remain disabled until explicitly enabled with a budget.
6. Usage distinguishes reported, estimated, unavailable, and not applicable.
7. Fallback cannot bypass permissions, scope, security, or budget gates.
8. One writer owns a worktree at a time; handoff requires a checkpoint and ownership transfer.
9. Handoff transfers task state and artifacts, never private reasoning or an assumed portable conversation.
10. Every run and retry is immutable and auditable.

## Progress reporting

Report stage status, contract delivery, and runtime evidence separately. Do not convert stage counts into effort-weighted completion or call contracts a working runtime.

Current Phase 11 status:
- 8 stages total.
- 0 stages complete.
- 2 in progress (R1 contracts and R3 account entitlement contracts/tooling).
- 6 planned.
- 0 live provider-routing runs and 0 cross-provider handoffs executed by this PR.
- Claude is the only enabled provider; optional providers remain disabled.

~~~mermaid
xychart-beta
  title "Phase 11 stage status"
  x-axis ["Complete", "In progress", "Planned"]
  y-axis "Stages" 0 --> 8
  bar [0, 2, 6]
~~~

R1's schema/fixture/validator artifacts and R3's offline entitlement contract/tooling are reviewable distribution-layer deliverables; runtime progress remains zero until the Hub executes H0/H3/H4 tests and local account evidence is captured.

## Recommended runtime delivery order

1. Complete H0 provider and worker spikes against pinned CLI versions.
2. Implement H1 identity, durable state, audit, and budget storage.
3. Implement H2 isolated workspaces and exclusive write leases.
4. Implement H3 Claude native-subscription adapter and usage capture.
5. Implement H4 routing, retries, review, verification, approvals, and checkpointed handoff.
6. Run R7 golden-task benchmarks before enabling adaptive scoring.
7. Add Codex first as an optional provider, then Gemini, Grok, and Cursor after compatibility gates pass.

## Out of scope

- Live API/model gateway or provider subprocess execution in this repository.
- Storing OAuth/API credentials.
- Enabling paid providers by default.
- Concurrent writes from multiple providers in one worktree.
- Automatic merge, deployment, or production actions.


## R3 account entitlement contract

See [account entitlement discovery](account-entitlement-discovery.md). R3 adds a strict provider-neutral snapshot contract, a policy registry, an offline-first CLI, synthetic fixtures, and CI tests. A provider plan label is not treated as proof of model access or remaining allowance. The initial policy keeps Claude Code subscription authentication as the only enabled route; Grok, Codex, Gemini, and Cursor remain disabled until separately reviewed.

The local tool consumes only an explicitly supplied sanitized JSON snapshot. It does not authenticate, call provider endpoints, read credential files, or select/switch accounts. Eligibility requires a fresh provider-reported plan tier, independently verified model access, active authentication, and authoritative remaining usage. Unknown or stale evidence returns `needs_human`; a reached limit or disallowed billing mode returns `ineligible`.

R3 status: **4/6 contract/tooling slices added; 0/2 runtime/live-evidence slices complete**. Synthetic fixtures are not actual account evidence.
