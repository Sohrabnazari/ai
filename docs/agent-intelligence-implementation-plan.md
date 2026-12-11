# Phase 10 — Agent Intelligence & Compatibility implementation plan

## Objective

Add a provider-independent agent intelligence layer that makes the Global Brain useful to multiple coding agents while preserving the repository and runtime boundaries already defined by the platform architecture.

## Milestones

| ID | Milestone | Deliverable | Exit gate |
|---|---|---|---|
| W1 | Research source catalog and governance | Seven-source registry, provenance fields, quarantine/promotion policy | Registry and policy validate; no bulk prompt content copied |
| W2 | Agent profile registry | Versioned role/capability/policy schema and sample profiles | Profiles validate and provider/model identity stays separate from role |
| W3 | Instruction and prompt-pattern registry | Canonical instruction classes, versioned role/project/workflow references, reusable patterns, provenance and provider projection contract | Pattern promotion is reviewed; policy, task intent and untrusted context remain distinct |
| W4 | Context compiler contract | Scope-safe retrieval plus per-run/per-turn instruction assembly, precedence, conflict, freshness, budget, provenance, omission and package digest | Golden fixtures prove isolation, precedence, deterministic assembly and reproducible provider projections |
| W5 | Provider-neutral workflow catalog | Research/plan/implement/review/verify/handover workflow definitions | At least two provider adapters consume the same workflow intent |
| W6 | Provider compatibility registry | CLI/version/capability matrix and change-monitoring process | Compatibility claims are evidence-backed and version-pinned |
| W7 | Evaluation harness | Golden tasks, safety regressions, retrieval and workflow metrics | Baseline runs are repeatable and stored by agent/version |
| W8 | Research ingestion and promotion pipeline | Metadata ingestion, quarantine, deduplication, reviewed pattern proposals | Scope-safe, idempotent intake with human approval before promotion |
| W9 | Technology and skill capability resolution | Evidence-backed mapping from task requirements and detected project stack to skills, agent profiles, provider/runtime support, and validation profiles | Golden fixtures prove correct selection, explicit unsupported states, version constraints, and no install-by-assumption |

## Dependencies

- W1 builds on B1/B2 provenance and trust taxonomy.
- W2/W3 align with B7 versioned skill/agent/template registries.
- W4 depends on B2 metadata and B4 retrieval abstraction.
- W5 reuses the shared core workflow contracts and provider adapter layer.
- W6 consumes provider manifests and versioned compatibility evidence.
- W9 depends on W2 agent profiles, W6 provider/runtime compatibility, and B7 versioned skill registries; it consumes the technology catalog and project evidence without duplicating package manifests.
- W7 evaluates W2–W6, W9, and the existing Engineering OS/Hub boundaries.
- W8 depends on B3 immutable ingestion and B6 reviewed knowledge promotion.

## Delivery sequence

1. W1: catalog sources and establish governance (this PR's initial implementation).
2. W2 + W3: define agent and instruction registries.
3. W4: define and test context compilation and instruction assembly, including precedence, per-turn task deltas, provider projections and cross-project isolation.
4. W5 + W6: connect provider-neutral workflows to adapter capability/version records.
5. W9: implement the capability resolver contract and golden selection fixtures.
6. W7: evaluate agent/skill selection, unsupported-capability handling, and end-to-end workflows.
7. W8: automate source metadata intake and reviewed promotion.

W2/W3 may proceed in parallel after W1. W5/W6 may proceed in parallel after provider contracts are stable. W9 follows W2/W6 and the versioned skill registry; W7 follows W9 and is a gate before broad rollout. W8 must reuse B3/B6; do not create a parallel ingestion or memory-promotion system.

## Definition of done

- Schemas and fixtures validate in CI.
- Each artifact has a documented owner and source of truth.
- No private Brain or project data is added to this public repository.
- Provider differences and unsupported instruction/message-role capabilities remain explicit.
- Persistent instructions, task requests and untrusted runtime context are represented separately; adapters never rely on prompt text as an authorization boundary.
- Retrieval/evaluation claims are backed by reproducible fixtures or runtime evidence.
- Runtime services, database migrations, and live provider execution are not claimed by a contract-only PR.

## Progress reporting

Phase progress is reported in two separate dimensions:
- **Contract/documentation delivery:** milestone artifacts present and validated.
- **Runtime/evidence delivery:** actual provider, retrieval, and orchestration behavior tested.

Do not average these into one percentage. A completed schema does not imply a working service.


## Claude Ultra efficiency integration

The Claude Ultra Engineering Efficiency workstream is tracked as C11–C17 in the integrated platform roadmap. It specializes execution for one Claude Code subscription without changing the provider-neutral Agent Intelligence role model.

- C11 defines usage and benchmark contracts plus Claude-only policy distribution.
- C12–C17 depend on Hub runtime implementation and Agent Intelligence/Engineering OS contracts.
- This repository does not implement the collector, router runtime, scheduler, or dashboard.
- Report C11 contract progress separately from runtime/evidence progress; do not claim runtime completion from schemas or documentation.
