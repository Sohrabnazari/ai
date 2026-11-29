# Phase 11 — Model and Skill Routing Observability

## Objective

Define and validate a provider-neutral routing foundation that selects skills and model runtimes by task domain, difficulty, risk, capability, measured quality, budget and availability. Make every decision explainable and every execution traceable. The actual router, runtime adapters, persistent Hub services and dashboard are implemented in the separate AI Coding Hub runtime repository.

## Milestones

| ID | Milestone | Deliverable | Exit gate |
|---|---|---|---|
| R1 | Routing architecture and policy contract | Routing pipeline, classification dimensions, eligibility/ranking rules, safety and ownership boundaries | Architecture reviewed; policy schema and example validate |
| R2 | Model capability and route registry | Versioned model/runtime capability, auth/billing mode, compatibility and price-source metadata | Model candidates can be filtered without conflating role, account and model identity |
| R3 | Skill discovery and selection contract | Scope-first retrieval, metadata shortlist, content reranking, load/version evidence | Selected/loaded skills are distinct; scope and budget invariants validate |
| R4 | Routing decision and usage telemetry contracts | Immutable decision and usage event schemas with correlation fields | Fixtures prove requested-vs-actual model and measured-vs-estimated usage separation |
| R5 | Golden evaluation and benchmark protocol | Sanitized task set, stratified comparisons, scorecard and regression harness contract | Repeatable baseline evidence by domain/difficulty/risk |
| R6 | Operator observability specification | Trace hierarchy, dashboard views, metrics, alerts, privacy and retention requirements | Task-to-model trace can be reconstructed from contract fixtures |
| R7 | Shadow, canary and adaptive policy governance | Policy promotion, confidence gates, rollback and human approval workflow | Candidate policy cannot affect production before evaluation and approval |

## Dependencies

- R1 consumes the Agent Intelligence role/profile contract (A2) and Hub model-gateway boundary (H3).
- R2 consumes provider compatibility evidence (A6) and H3.
- R3 consumes the versioned skill registry (B7), context-package contract (A4) and authorized Brain retrieval boundary.
- R4 aligns with the Hub RunAttempt/UsageEvent/AuditEvent ownership in the platform data model.
- R5 consumes agent evaluation foundations (A7), R1–R4 and Engineering OS evidence.
- R6 aligns with Hub operator experience (H5) and Engineering OS derived progress views (E7).
- R7 depends on R5/R6 and Hub orchestration/approval gates (H4).

## Delivery sequence

1. R1–R4: contract foundation and fixtures; no runtime routing claims.
2. R5: evaluation datasets and repeatable comparisons after the contract foundation is stable.
3. R6: operator requirements consumed by the Hub UI/observability implementation.
4. R7: shadow/canary and adaptive governance after baseline quality and trace coverage exist.

R1–R4 may be designed in parallel, but R5 is a gate before live policy optimization. R7 must not be implemented as an unbounded self-modifying router.

## Current phase status for this branch

- 7 milestones total.
- 4 milestones (R1–R4) have initial architecture/schema/fixture/validator artifacts and are in progress.
- 3 milestones (R5–R7) remain planned.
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
