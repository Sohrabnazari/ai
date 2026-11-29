# Phase 10 — Agent Intelligence & Compatibility implementation plan

## Objective

Add a provider-independent agent intelligence layer that makes the Global Brain useful to multiple coding agents while preserving the repository and runtime boundaries already defined by the platform architecture.

## Milestones

| ID | Milestone | Deliverable | Exit gate |
|---|---|---|---|
| A1 | Research source catalog and governance | Seven-source registry, provenance fields, quarantine/promotion policy | Registry and policy validate; no bulk prompt content copied |
| A2 | Agent profile registry | Versioned role/capability/policy schema and sample profiles | Profiles validate and provider/model identity stays separate from role |
| A3 | Instruction and prompt-pattern registry | Canonical instruction/pattern format, provenance, provider projection contract | Pattern promotion is reviewed and traceable |
| A4 | Context compiler contract | Scope, retrieval, conflict, freshness, budget, and omission contracts | Golden retrieval fixtures prove isolation and reproducibility |
| A5 | Provider-neutral workflow catalog | Research/plan/implement/review/verify/handover workflow definitions | At least two provider adapters consume the same workflow intent |
| A6 | Provider compatibility registry | CLI/version/capability matrix and change-monitoring process | Compatibility claims are evidence-backed and version-pinned |
| A7 | Evaluation harness | Golden tasks, safety regressions, retrieval and workflow metrics | Baseline runs are repeatable and stored by agent/version |
| A8 | Research ingestion and promotion pipeline | Metadata ingestion, quarantine, deduplication, reviewed pattern proposals | Scope-safe, idempotent intake with human approval before promotion |

## Dependencies

- A1 builds on B1/B2 provenance and trust taxonomy.
- A2/A3 align with B7 versioned skill/agent/template registries.
- A4 depends on B2 metadata and B4 retrieval abstraction.
- A5 reuses the shared core workflow contracts and provider adapter layer.
- A6 consumes provider manifests and versioned compatibility evidence.
- A7 evaluates A2–A6 and the existing Engineering OS/Hub boundaries.
- A8 depends on B3 immutable ingestion and B6 reviewed knowledge promotion.

## Delivery sequence

1. A1: catalog sources and establish governance (this PR's initial implementation).
2. A2 + A3: define agent and instruction registries.
3. A4: define and test context compilation, including cross-project isolation.
4. A5 + A6: connect provider-neutral workflows to adapter capability/version records.
5. A7: add golden evaluation harness and baseline.
6. A8: automate source metadata intake and reviewed promotion.

A2/A3 may proceed in parallel after A1. A5/A6 may proceed in parallel after provider contracts are stable. A7 is a gate before broad rollout. A8 must reuse B3/B6; do not create a parallel ingestion or memory-promotion system.

## Definition of done

- Schemas and fixtures validate in CI.
- Each artifact has a documented owner and source of truth.
- No private Brain or project data is added to this public repository.
- Provider differences and unsupported capabilities remain explicit.
- Retrieval/evaluation claims are backed by reproducible fixtures or runtime evidence.
- Runtime services, database migrations, and live provider execution are not claimed by a contract-only PR.

## Progress reporting

Phase progress is reported in two separate dimensions:
- **Contract/documentation delivery:** milestone artifacts present and validated.
- **Runtime/evidence delivery:** actual provider, retrieval, and orchestration behavior tested.

Do not average these into one percentage. A completed schema does not imply a working service.


## Claude Ultra efficiency integration

The Claude Ultra Engineering Efficiency workstream is tracked as C1–C7 in the integrated platform roadmap. It specializes execution for one Claude Code subscription without changing the provider-neutral Agent Intelligence role model.

- C1 defines usage and benchmark contracts plus Claude-only policy distribution.
- C2–C7 depend on Hub runtime implementation and Agent Intelligence/Engineering OS contracts.
- This repository does not implement the collector, router runtime, scheduler, or dashboard.
- Report C1 contract progress separately from runtime/evidence progress; do not claim runtime completion from schemas or documentation.
