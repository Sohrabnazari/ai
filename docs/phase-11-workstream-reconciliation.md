# Phase 11 workstream reconciliation

**Status:** coordination and deduplication contract in progress.  
**Snapshot:** 2026-11-29.  
**Base:** `feat/phase-11-adaptive-provider-routing-2026-11-29` (PR #50).

## Why this exists

A repository-wide branch and pull-request audit found multiple open Phase 11 drafts covering the same Claude routing, task classification, skill selection, usage accounting, and orchestration responsibilities. They were created on different base branches and use overlapping milestone labels. Treating each as an independent global phase would double-count work and produce conflicting policy/schema/roadmap updates.

This change does not replace those PRs or mark them merged. It records the overlap, dependency and ownership relationships so the next implementation does not duplicate existing work.

## Repository audit snapshot

- **60 branches** found.
- **55 pull requests** found: 52 open, 3 closed, 0 merged at audit time.
- The current Phase 11 provider-routing PR is #50, based on the Phase 10 Agent Intelligence compatibility branch.
- Related PRs remain open draft reviews. A branch or draft PR is evidence that artifacts exist for review; it is not evidence of a merged or running runtime.

## Existing workstreams

| PR | Branch | Existing scope | Relationship / required action |
|---:|---|---|---|
| [#50](https://github.com/Sohrabnazari/ai/pull/50) | `feat/phase-11-adaptive-provider-routing-2026-11-29` | Provider-neutral adapter, routing policy, usage, handoff contracts (R1–R8) | Keep as the provider-neutral contract foundation |
| [#37](https://github.com/Sohrabnazari/ai/pull/37) | `feat/claude-ultra-orchestration-efficiency-phase-11-2026-11-29` | Claude subscription-only routing, model discovery, scoring, bounded orchestration (C1–C7) | Canonical candidate for Claude-only subscription policy; align with #50 |
| [#51](https://github.com/Sohrabnazari/ai/pull/51) | `feat/claude-ultra-efficiency-2026-11-29` | Cache-aware efficiency, usage baseline, benchmark contracts, Claude-only pack/skill (C1–C7) | Overlaps #37; preserve unique benchmark/pack value, reconcile duplicate policies and schemas |
| [#43](https://github.com/Sohrabnazari/ai/pull/43) | `feat/model-skill-routing-observability-phase-11-2026-11-29` | Task classification, skill routing, routing decisions, usage telemetry, observability (M1–M7) | Shared routing/skill/evaluation layer; align its policy and event schemas with #50/#37 |
| [#26](https://github.com/Sohrabnazari/ai/pull/26) | `feat/cost-aware-model-routing-usage-ledger-2026-11-29` | Cost-aware routing, usage ledger, budget reservation, evaluation | Stacked on #37; extend its usage semantics rather than creating a second router |
| [#31](https://github.com/Sohrabnazari/ai/pull/31) | `feat/claude-ultra-routing-efficiency-2026-11-29` | Earlier broad synthesis of Claude-first routing, efficiency, handoff and telemetry | Compare unique artifacts against #37/#43/#50; do not advance duplicate contracts blindly |
| [#53](https://github.com/Sohrabnazari/ai/pull/53) | `feat/ai-dev-orchestrator-core-2026-11-29` | Agent Router, DAG Scheduler, Agent Runtime, Workspace Manager contracts | Orchestration contract consumer; runtime remains in AI Coding Hub |
| [#29](https://github.com/Sohrabnazari/ai/pull/29) | `feat/personal-ai-toolchain-integration-phase-11-2026-11-29` | Local toolchain inventory, Claude/Grok profile, skills and MCP | Optional local profile; does not redefine the Claude-only default |
| [#27](https://github.com/Sohrabnazari/ai/pull/27) | `feat/claude-grok-subscription-orchestration-2026-11-29` | Opt-in Claude Pro + Grok profile | Separate profile variant; incompatible with the single Claude Ultra default if treated as the default policy |

All nine PRs above were open draft PRs in the audit snapshot. Their own base branches differ; review the dependency chain before retargeting or merging.

## Overlap and ownership map

### Routing foundation — 3 workstreams

- #50 owns the provider adapter lifecycle, hard eligibility gates, cross-provider handoff contract, and provider registration policy.
- #43 owns task classification, skill retrieval/selection, immutable routing-decision evidence, and observability.
- #26 owns usage/cost reconciliation and budget reservation, and is stacked on #37.

Do not introduce another task router, usage ledger, or policy registry. Reuse the canonical Engineering OS task lifecycle and define stable schema references between these artifacts.

### Claude subscription and efficiency — 3 workstreams

- #37 is the Claude subscription-only routing and orchestration policy candidate.
- #51 contributes cache-aware efficiency measurement, golden-task benchmark design, and an installable Claude-only pack/skill.
- #31 is an earlier broad synthesis and needs a unique-artifact comparison before it is advanced.

The default remains one Claude Code native-subscription identity. Do not silently enable Grok, Codex, Gemini, Cursor, Anthropic API billing, account rotation, or paid fallback.

### Orchestration and profiles — 3 workstreams

- #53 defines reusable orchestration module contracts, not running processes.
- #29 defines a local toolchain profile with a broader provider inventory; it is not the initial subscription policy.
- #27 defines an opt-in Claude + Grok profile; it must remain separate from the single-Claude default.

## Canonical dependency order

~~~mermaid
flowchart TD
  P50[PR #50: provider adapter and handoff contracts] --> P37[PR #37: Claude subscription policy]
  P50 --> P43[PR #43: model and skill routing]
  P37 --> P51[PR #51: Claude efficiency benchmark and pack]
  P37 --> P26[PR #26: usage and budget ledger]
  P43 --> P53[PR #53: orchestration contract consumer]
  P50 --> P29[PR #29: optional local toolchain profile]
  P50 --> P27[PR #27: optional Claude + Grok profile]
  P31[P31: earlier synthesis] -. unique-artifact triage .-> P37
  P31 -. unique-artifact triage .-> P43
~~~

This is a proposed review order, not a claim that the PRs are merged or that every branch can be merged without conflict. The PRs with a different base branch require a separate dependency review.

## Phase and progress accounting

The platform roadmap on the base branch contains **11 numbered delivery phases**. Other extension PRs also use “Phase 11” as a local workstream label; those local phase counts must not be added together as if they were distinct global phases.

For the provider-routing workstream in PR #50:

| Stage | Scope | Snapshot state |
|---|---|---|
| R1 | Adapter, routing, usage and handoff contracts | In progress |
| R2 | Task classification and intelligent routing | Planned; related contract work exists in #37/#43 |
| R3 | Subscription-aware auth, usage and budgets | Planned; related contract work exists in #26/#37/#51 |
| R4 | Skill and context routing | Planned; related contract work exists in #43 |
| R5 | Execution orchestration and escalation | Planned; related contract work exists in #37/#53 |
| R6 | Checkpointed cross-provider handoff | Planned; contract exists in #50 |
| R7 | Evaluation and adaptive optimization | Planned; related evaluation contracts exist in #43/#51 |
| R8 | Dynamic provider onboarding and operator controls | Planned; related profile/registry work exists in #29 |

**PR #50 Phase 11: 0/8 complete, 1/8 in progress, 7/8 planned.** These are stage states, not effort-weighted completion.

~~~mermaid
xychart-beta
  title "Provider-routing stages (PR #50)"
  x-axis ["Complete", "In progress", "Planned"]
  y-axis "Stages" 0 --> 8
  bar [0, 1, 7]
~~~

### Overlap inventory

~~~mermaid
xychart-beta
  title "Open draft workstreams by overlap group"
  x-axis ["Routing", "Claude efficiency", "Runtime orchestration", "Profile variants"]
  y-axis "Workstreams" 0 --> 3
  bar [3, 3, 1, 2]
~~~

## Next tasks

1. **Review and reconcile the existing drafts.** Confirm #37 as the Claude-only policy source, #50 as the provider-neutral adapter/handoff source, and #43 as the model/skill routing and observability source. Resolve duplicate schema names and roadmap updates before combining artifacts.
2. **Execute H0, not another paper implementation.** The repository already contains H0 protocols/runbooks (PRs #14 and #24). They are not execution evidence. Run the ten provider/worker discovery scenarios on the intended host and capture real CLI versions, auth mode, permissions, session resume/cancel behavior, isolation, and failure evidence. Current runtime execution evidence remains **0/10**.
3. **After H0 approval, implement the runtime in the AI Coding Hub repository.** Follow H1 control plane → H2 isolated workers → H3 Claude native-subscription adapter → H4 orchestration/approvals. This template repository must not absorb runtime servers, databases, secrets, worker images, or dashboards.

The next runtime task is therefore blocked on H0 execution evidence and the AI Coding Hub runtime repository. This PR adds a coordination artifact to this repository; it does not pretend to implement runtime routing.

## Machine-readable source and validation

- Registry: [`registry/phase-11-workstreams.json`](../registry/phase-11-workstreams.json)
- Schema: [`schemas/phase-11-workstreams.schema.json`](../schemas/phase-11-workstreams.schema.json)
- Validator: [`tests/platform/validate_phase11_workstreams.py`](../tests/platform/validate_phase11_workstreams.py)

The registry records the PR/branch snapshot and workstream relationships. It deliberately does not mark any draft PR merged or any runtime stage complete.


## R3 follow-up: provider account entitlement inventory

The next non-duplicative R3 contract/tooling slice is tracked on `feat/phase-11-provider-account-entitlement-inventory-2026-11-29`. It reuses the account-slot model from PR #29, provider eligibility contracts from PR #50, shared usage accounting from PR #26, and unknown-usage review gate from PR #81.

It adds a private inventory schema and offline validator/report CLI. It does not introduce a second router or usage ledger, and it does not claim that any real account was inspected. Provider-specific auth/plan probes remain blocked until documented read-only interfaces are verified. See [the account entitlement inventory guide](provider-account-entitlement-inventory.md).
