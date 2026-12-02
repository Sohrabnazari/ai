# Phase 11 — Model and Skill Routing Observability

## Objective

Define and validate a provider-neutral routing foundation that selects skills and model runtimes by task domain, difficulty, risk, capability, measured quality, budget and availability. Make every decision explainable and every execution traceable. The actual router, runtime adapters, persistent Hub services and dashboard are implemented in the separate AI Coding Hub runtime repository.

## Milestones

| ID | Milestone | Deliverable | Exit gate |
|---|---|---|---|
| R11 | Routing architecture and policy contract | Routing pipeline, classification dimensions, eligibility/ranking rules, safety and ownership boundaries | Architecture reviewed; policy schema and example validate |
| R12 | Model capability and route registry | Versioned model/runtime capability, auth/billing mode, compatibility and price-source metadata | Model candidates can be filtered without conflating role, account and model identity |
| R13 | Skill discovery and selection contract | Scope-first retrieval, metadata shortlist, content reranking, load/version evidence | Selected/loaded skills are distinct; scope and budget invariants validate |
| R14 | Routing decision and usage telemetry contracts | Immutable decision and usage event schemas with correlation fields | Fixtures prove requested-vs-actual model and measured-vs-estimated usage separation |
| R15 | Golden evaluation and benchmark protocol | Sanitized task set, stratified comparisons, scorecard and regression harness contract | Repeatable baseline evidence by domain/difficulty/risk |
| R16 | Operator observability specification | Trace hierarchy, dashboard views, metrics, alerts, privacy and retention requirements | Task-to-model trace can be reconstructed from contract fixtures |
| R17 | Shadow, canary and adaptive policy governance | Policy promotion, confidence gates, rollback and human approval workflow | Candidate policy cannot affect production before evaluation and approval |

## Dependencies

- R11 consumes the Agent Intelligence role/profile contract (A18) and Hub model-gateway boundary (H3).
- R12 consumes provider compatibility evidence (A22) and H3.
- R13 consumes the versioned skill registry (B7), context-package contract (A20) and authorized Brain retrieval boundary.
- R14 aligns with the Hub RunAttempt/UsageEvent/AuditEvent ownership in the platform data model.
- R15 consumes agent evaluation foundations (A23), R11–R14 and Engineering OS evidence.
- R16 aligns with Hub operator experience (H5) and Engineering OS derived progress views (E7).
- R17 depends on R15/R16 and Hub orchestration/approval gates (H4).

## Delivery sequence

1. R11–R14: contract foundation and fixtures; no runtime routing claims.
2. R15: evaluation datasets and repeatable comparisons after the contract foundation is stable.
3. R16: operator requirements consumed by the Hub UI/observability implementation.
4. R17: shadow/canary and adaptive governance after baseline quality and trace coverage exist.

R11–R14 may be designed in parallel, but R15 is a gate before live policy optimization. R17 must not be implemented as an unbounded self-modifying router.

## Current phase status for this branch

- 7 milestones total.
- 4 milestones (R11–R14) have initial architecture/schema/fixture/validator artifacts and are in progress.
- 3 milestones (R15–R17) remain planned.
- 0 milestones are complete pending review and CI evidence.
- Runtime router, provider dispatch, telemetry ingestion, evaluation execution and dashboard are not implemented here.

The branch therefore reports **4/7 milestones in progress**, not 4/7 complete. Runtime/evidence delivery is **0/7**. Update the roadmap registry and this section together when milestone state changes.

## Implementation boundaries

This repository may contain schemas, policy examples, fixtures, validation scripts, provider-neutral documentation and reusable skill metadata. It must not contain:
- Hub server code, API endpoints, workers, queues, database migrations or deployment manifests;
- real subscription account IDs, OAuth tokens, API keys, cookies or auth files;
- private project source, task prompts, Brain exports or production traces;
- provider-specific claims that have not been tested against a pinned runtime version.

The Hub consumes pinned contracts from this repository. Engineering OS remains the task-state source of truth. AgentMemory remains the canonical memory source. Project Brain remains project-owned.

## Definition of done

- All schemas and fixtures validate in CI.
- The validator checks cross-record invariants and rejects misleading cost/account/model attribution.
- The policy example uses logical aliases and contains no credentials.
- README, architecture and machine-readable roadmap describe the same ownership boundaries and phase state.
- No runtime implementation or live performance claim is implied.
