# Phase 11 — Adaptive Provider Routing & Cross-Provider Handoff plan

## Objective

Add provider-independent routing and handoff contracts. Start with Claude Code native-subscription authentication and allow new providers to be registered later without rewriting the orchestrator.

Phase 11 extends Agent Intelligence (A25–A32) and Remote AI Hub (H0–H6); it does not replace or renumber them. This repository ships contracts, schemas, fixtures, documentation, and validators. Live execution remains in the separate AI Coding Hub.

## Priority reset — first useful cross-provider handoff

The first practical outcome is not a general autonomous multi-provider router. It is a **single-task, checkpointed Claude-to-Codex continuation** that preserves work and fails safely. This is a runtime deliverable for the separate AI Coding Hub; this repository supplies and validates its reusable contracts.

### P0 — implement first

1. **Reuse the existing authorities.** Engineering OS owns task state, approval, acceptance criteria, and evidence. AI Coding Hub owns run attempts, provider dispatch, usage, checkpoint storage, and the handoff journal. Reuse Phase 12 P7 recovery, Phase 11 provider routing, the canonical provider-handoff schema, and the existing private provider-account inventory. Do not add a task store, usage ledger, account registry, or second router.
2. **Make source exhaustion safe.** An authoritative limit-reached signal pauses the source run. Unknown/stale/non-authoritative usage goes to human review. Token counts and API-equivalent estimates are never subscription quota.
3. **Checkpoint before switching.** Stop new writes, wait for or cancel in-flight operations, preserve tracked and untracked changes, capture Git base/head and patch digest, changed files, validation evidence, context manifest, and an exclusive ownership fencing token. Keep raw prompts, raw model output, credentials, private paths, and raw session IDs out of the public repository.
4. **Require an operator-approved destination.** Run the existing Claude/Codex authentication probes and provider preflight. Confirm the destination's billing mode is the intended subscription path—not API metering—and verify the exact CLI/model/capabilities and compatibility. A plan label or successful login alone is insufficient. If quota evidence is unavailable, show it as unknown and require an explicit operator decision; do not fabricate an availability signal.
5. **Transfer one bounded task.** Create the handoff package with requirements, acceptance criteria, approved write scope, decisions, completed/remaining work, blockers, context references, checkpoint hashes, and verification evidence. Release the source lease before granting the destination lease.
6. **Resume and verify.** The destination inspects the repository instructions, worktree, checkpoint, and diff before editing. It continues only the unfinished work, then runs the remaining checks and an independent review. Task completion remains owned by Engineering OS; push, PR publication, merge, and deployment remain separately approval-gated.

### P0 acceptance gate

- [ ] An authoritative source usage-limit event pauses a Claude run; unknown usage pauses for human review.
- [ ] The checkpoint preserves tracked/untracked changes and can be integrity-checked before resume.
- [ ] A handoff is rejected while another worker owns the write lease.
- [ ] Codex is not dispatchable until its provider-specific preflight, subscription billing mode, capabilities, compatibility, and explicit enablement are verified.
- [ ] The operator explicitly approves the destination run; no API billing or account rotation occurs.
- [ ] Codex receives the complete task package and continues in the same isolated workspace without losing or overwriting work.
- [ ] The receiving worker revalidates completed work, finishes outstanding acceptance criteria, and produces evidence for independent review.
- [ ] Exhaustion, unknown quota, failed authentication, incompatible model, workspace drift, or failed recovery leaves the task safely paused/blocked with the checkpoint intact.

### P1/P2 — defer until the vertical slice passes

- **P1:** authoritative provider-specific usage adapters where officially supported; automated preflight refresh; bounded retry/resume automation; provider-neutral run diagnostics and handoff success metrics.
- **P2:** dynamic multi-provider scoring, automatic selection among several eligible providers, parallel multi-provider execution, shared quota/capacity optimization, remote/cloud continuation, and adaptive policy optimization.

These later capabilities must reuse the P0 handoff and existing ownership contracts. Do not implement them as prerequisites for the first useful Claude-to-Codex continuation. Automatic account rotation, quota pooling, and silent API fallback remain prohibited rather than deferred features.

## Eight delivery stages

| Stage | Scope | Deliverables | Exit gate | State |
|---|---|---|---|---|
| R18 | Adapter and capability contracts | Adapter lifecycle, provider registry, routing policy, usage and handoff schemas | Contracts/fixtures validate; auth and billing are explicit | In progress |
| R19 | Task classification and intelligent routing | Task taxonomy, risk/complexity classification, hard gates, candidate scoring | Golden cases select only eligible candidates and explain decisions | Planned |
| R20 | Subscription-aware auth, usage, and budgets | Native subscription sessions, API metering, hard limits, paid-fallback approval | No silent billing switch; budget exhaustion stops safely | Planned |
| R21 | Skill and context routing | Skill retrieval, context compilation, token budgets, provenance | Reproducible scoped context with measurable omissions | Planned |
| R22 | Execution orchestration and escalation | Provider-neutral run lifecycle, retries, verification, review/approval gates | One-provider vertical slice completes with immutable evidence | Planned |
| R23 | Checkpointed cross-provider handoff | Pause/cancel, Git checkpoint, patch manifest, exclusive worktree ownership | Provider resumes from a verified checkpoint without concurrent writers | Planned |
| R24 | Evaluation and adaptive optimization | Golden tasks, quality/usage/latency telemetry, regression/handoff metrics | Reproducible baseline and evidence-backed policy comparison | Planned |
| R25 | Dynamic provider onboarding and operator controls | Adapter discovery, auth, compatibility gate, registry reload, enable/disable | Second provider added without orchestrator changes | Planned |

### Dependency graph

~~~mermaid
flowchart TD
  R18[R18 Adapter contracts] --> R19[R19 Task routing]
  R18 --> R20[R20 Subscription and budgets]
  R19 --> R21[R21 Skills and context]
  R19 --> R22[R22 Execution orchestration]
  R20 --> R22
  R21 --> R22
  R22 --> R23[R23 Provider handoff]
  R19 --> R24[R24 Evaluation]
  R20 --> R24
  R21 --> R24
  R22 --> R24
  R23 --> R24
  R24 --> R25[R25 Dynamic onboarding]
~~~

Platform dependencies: R18 consumes H0 execution evidence and A30 compatibility metadata; R19/R21 consume A26 profiles, A28 context contracts, and A29 workflows; R20/R22/R23 are Hub H1–H4 runtime work; R24 consumes A31 evaluation; R25 integrates with Hub H5/H6.

## R18 contract foundation

This PR adds:
- JSON Schema Draft 2020-12 contracts for adapter registrations, routing policy, usage events, and handoff packages.
- A registry with Claude Code enabled using native subscription authentication.
- Codex CLI, Gemini CLI, Grok Build, and Cursor Agent registered but disabled.
- Zero-USD external API spend ceiling and explicit approval for paid fallback.
- Fixtures, a standard-library validator, and CI wiring.

R18 remains in progress until CI passes and the contract is reviewed. No live provider behavior is claimed.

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

Initial Phase 11 status:
- 8 stages total.
- 0 stages complete.
- 1 in progress (R18 contract foundation).
- 7 planned.
- 0 live provider-routing runs and 0 cross-provider handoffs executed by this PR.
- Claude is the only enabled provider; optional providers remain disabled.

~~~mermaid
xychart-beta
  title "Phase 11 stage status"
  x-axis ["Complete", "In progress", "Planned"]
  y-axis "Stages" 0 --> 8
  bar [0, 1, 7]
~~~

R18's schema/fixture/validator artifacts are the initial contract deliverable; runtime progress remains zero until the Hub executes H0/H3/H4 tests.

## Recommended runtime delivery order

1. Complete H0 provider and worker spikes against pinned CLI versions.
2. Implement H1 identity, durable state, audit, and budget storage.
3. Implement H2 isolated workspaces and exclusive write leases.
4. Implement H3 Claude native-subscription adapter and usage capture.
5. Implement H4 routing, retries, review, verification, approvals, and checkpointed handoff.
6. Run R24 golden-task benchmarks before enabling adaptive scoring.
7. Add Codex first as an optional provider, then Gemini, Grok, and Cursor after compatibility gates pass.

## Out of scope

- Live API/model gateway or provider subprocess execution in this repository.
- Storing OAuth/API credentials.
- Enabling paid providers by default.
- Concurrent writes from multiple providers in one worktree.
- Automatic merge, deployment, or production actions.
