# Phase 10 implementation plan — Brain Agent Workforce

## Goal

Deliver reusable, provider-neutral contracts for the agent workforce and its two high-value activation paths: learning journeys and content production. Keep personal data and runtime services outside this template repository.

## Subphases and status

| Subphase | Scope | Deliverable | Branch status |
|---|---|---|---|
| 10.1 | Agent workforce | Role registry, agent schema, least-privilege contracts | Artifacts added |
| 10.2 | Orchestration | Three durable workflow definitions, dependencies, approval gates | Artifacts added |
| 10.3 | Learning | Learning journey schema, modules, prerequisites, exercises, rubrics, progress evidence | Artifacts added |
| 10.4 | Content | Source-grounded brief, factual claims, channel drafts, editorial and publication gates | Artifacts added |
| 10.5 | Governance and evaluation | Fixtures, deterministic validation, CI integration, acceptance metrics | Artifacts added; CI pending |
| 10.6 | Runtime vertical slices | Implement in private Brain/OS/Hub runtime, starting with research-to-knowledge | Not started |

Artifact presence is not runtime completion. The first five subphases define and validate contracts; the sixth requires implementation in the runtime repositories.

## Work packages

### 10.1 Agent workforce

- Register logical roles for coordination, research, knowledge extraction/curation/validation, learning, content, quality, production, and publishing.
- Keep roles independent of model/provider identities.
- Define capabilities, prohibited actions, allowed tools, autonomy level, approval policy, and model tier.
- Reuse the same runtime for multiple roles until isolation/throughput evidence requires separate workers.

Acceptance: registry validates; every role has bounded responsibilities and prohibited actions; publisher is approval-gated.

### 10.2 Durable workflows

- Research-to-knowledge: discover → extract → validate → propose canonical write.
- Goal-to-learning: assess gap → design journey → tutor → assess → recommend progress changes.
- Knowledge-to-content: select angle → draft → editorial review → visual brief → approved publication.
- Validate agent references, unique step IDs, known dependencies, and acyclic graphs.

Acceptance: all workflow steps resolve to registered agents; dependencies are acyclic; canonical writes and publication have explicit human gates.

### 10.3 Learning journey

- Capture learning objective and target proficiency.
- Model modules, measurable outcomes, prerequisites, resources, exercises, and assessment rubrics.
- Record progress events separately from generated curriculum.
- Require submitted work/evidence for proficiency claims.

Acceptance: fixture validates; completion cannot be inferred from reading or generated summaries alone.

### 10.4 Content pipeline

- Require source knowledge IDs and supporting knowledge IDs for every factual claim.
- Separate source facts, inference, and personal-experience claims.
- Support blog, LinkedIn, X, GitHub, and newsletter output profiles.
- Keep drafts versioned; approval is bound to the exact content hash.
- Keep publishing manual-only by default.

Acceptance: fixture validates; publisher rejects missing or stale hash-bound approval; no external action occurs in this repository.

### 10.5 Governance and evaluation

- Validate schemas and registries with standard-library checks.
- Add negative regression cases for unknown agents, dependency cycles, and approval bypass.
- Add CI step and roadmap evidence.
- Later add evaluation datasets for source attribution, retrieval authorization, learning outcomes, factuality, and cost.

Acceptance: CI passes; no private data, credentials, or runtime state is committed.

### 10.6 Runtime vertical slices

Implement in the private Brain/OS/Hub runtime, not here:

1. Research-to-knowledge with immutable source records and idempotent ingestion.
2. Goal-to-learning with persisted journey state and evidence-backed assessment.
3. Knowledge-to-content with revision storage, editorial review, and manual publication approval.

Before runtime work, decide the actual service/repository boundary, storage adapter, provider gateway, authentication, and observability. Use existing Engineering OS task/approval state and AI Coding Hub run state rather than creating parallel databases.

## Dependencies

- Phase 9 B3: immutable source ingestion and scope-aware deduplication.
- Phase 9 E3: ownership claims and concurrency controls.
- Phase 9 H0: provider/worker evidence before remote runtime commitments.
- Existing B1/B2 knowledge taxonomy and provenance contracts.
- Existing E1/E2 project/task contracts and state machine.

## Risks and controls

| Risk | Control |
|---|---|
| Agent sprawl and cost | Logical roles, capability routing, deterministic code for deterministic work |
| Context leakage | Scope authorization before retrieval/ranking |
| Unverified knowledge | Provenance, trust lifecycle, review gate |
| False learning progress | Practical evidence and explicit assessment |
| Fabricated personal experience | Claims must be tagged and supported by user-provided evidence |
| Copyright/privacy leakage | Attribution, license and sensitivity review |
| Unapproved publishing | Immutable revision hash + explicit human approval |
| Duplicate task/run state | Engineering OS owns tasks; Hub owns runs |

## Definition of done

- Schemas, registries, workflow definitions, fixtures, and validator are committed.
- CI passes on the pull request.
- README and roadmap link to the design and show milestone counts.
- PR remains open for human review; no merge, deployment, or external publishing is performed.
