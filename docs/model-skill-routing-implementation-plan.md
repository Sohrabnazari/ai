# Phase 11 — Model and Skill Routing Observability

## Objective

Define and validate a provider-neutral routing foundation that selects skills and model runtimes by task domain, difficulty, risk, capability, measured quality, budget and availability. Make every decision explainable and every execution traceable. The actual router, runtime adapters, persistent Hub services and dashboard are implemented in the separate AI Coding Hub runtime repository.

## Milestones

| ID | Milestone | Deliverable | Exit gate |
|---|---|---|---|
| R26 | Routing architecture and policy contract | Routing pipeline, classification dimensions, eligibility/ranking rules, safety and ownership boundaries | Architecture reviewed; policy schema and example validate |
| R27 | Model capability and route registry | Versioned model/runtime capability, auth/billing mode, compatibility and price-source metadata | Model candidates can be filtered without conflating role, account and model identity |
| R28 | Skill discovery and selection contract | Scope-first retrieval, metadata shortlist, content reranking, load/version evidence | Selected/loaded skills are distinct; scope and budget invariants validate |
| R29 | Routing decision and usage telemetry contracts | Immutable decision and usage event schemas with correlation fields | Fixtures prove requested-vs-actual model and measured-vs-estimated usage separation |
| R30 | Golden evaluation and benchmark protocol | Versioned synthetic/sanitized task corpus, baseline/routed comparisons, result schema, scorecard and regression harness contract | Repeatable paired baseline evidence by domain/difficulty/risk; at least five valid repetitions per task/configuration |
| R31 | Operator observability specification | Trace hierarchy, dashboard views, metrics, alerts, privacy and retention requirements | Task-to-model trace can be reconstructed from contract fixtures |
| R32 | Shadow, canary and adaptive policy governance | Policy promotion, confidence gates, rollback and human approval workflow | Candidate policy cannot affect production before evaluation and approval |

## Dependencies

- R26 consumes the Agent Intelligence role/profile contract (A58) and Hub model-gateway boundary (H3).
- R27 consumes provider compatibility evidence (A62) and H3.
- R28 consumes the versioned skill registry (B7), context-package contract (A60) and authorized Brain retrieval boundary.
- R29 aligns with the Hub RunAttempt/UsageEvent/AuditEvent ownership in the platform data model.
- R30 consumes agent evaluation foundations (A63), R26–R29 and Engineering OS evidence.
- R31 aligns with Hub operator experience (H5) and Engineering OS derived progress views (E7).
- R32 depends on R30/R31 and Hub orchestration/approval gates (H4).

## Delivery sequence

1. R26–R29: routing and telemetry contract foundation.
2. R30: publish a synthetic starter corpus, evaluation schemas, stratification rules and a not-run fixture; integrate with the generic Agent Intelligence evaluator (A63) when available.
3. R31: operator requirements consumed by the Hub UI/observability implementation.
4. R32: shadow/canary and adaptive governance after baseline quality and trace coverage exist.

R26–R29 may be designed in parallel. R30 contract design can proceed before A63, but benchmark execution is blocked until the generic evaluator and runtime evidence path exist. R30 remains a gate before live policy optimization. R32 must not be implemented as an unbounded self-modifying router.

## Current phase status for this branch

- 7 milestones total.
- 5 milestones (R26–R30) have initial architecture/schema/fixture/validator artifacts and are in progress.
- 2 milestones (R31–R32) remain planned.
- 0 milestones are complete pending review and CI evidence.
- R30 contains 8 synthetic task cases; benchmark runs are **0** and no quality, latency, usage or cost result is claimed.
- Runtime router, provider dispatch, telemetry ingestion, evaluator execution and dashboard are not implemented here.

The branch therefore reports **5/7 milestones in progress**, not 5/7 complete. Runtime benchmark execution is **0**. A63 integration remains a dependency for repeatable execution. Update the roadmap registry and this section together when milestone state changes.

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
