# Fast Decision Models for AI-Native Software Engineering

**Status:** implementation-agent design guidance; documentation only  
**Source:** user-provided video subtitle transcript, supplied 2026-12-03  
**Audience:** Agent Intelligence, AI Coding Hub, Engineering OS, Brain retrieval, provider adapter and evaluation owners

## 1. Purpose

This guide translates the video's decision-model patterns into a practical engineering-platform capability. The central idea is to use a fast, constrained classifier/decision model for bounded choices, and reserve generative reasoning models and coding agents for work that genuinely requires synthesis, explanation or implementation.

A decision model is not a smaller replacement for an engineer or coding agent. It is a low-latency signal producer that can answer a narrowly specified question from an allowed set of outcomes, for example:

- Which existing skill best matches this task?
- Which verified model/runtime tier is a candidate for this task?
- Is this event routine, risky, ambiguous or human-review-required?
- Which known document or code section is most relevant to a query?
- Which pre-approved workflow or UI template is the closest match?

The decision model returns a typed recommendation. Existing deterministic policy, account entitlement, task state, permissions and human approvals remain authoritative.

This guide extends the existing Jev/AvalAI decision-engine contract (merged PR #163), Agent Intelligence, cost-aware routing and Phase 11 routing policy. It does not create another model router, skill registry, task store, workflow engine, orchestrator or usage ledger.

## 2. Source interpretation and evidence limits

The transcript describes 19 examples across spreadsheets, customer triage, advertising, media, customer profiling, backlinks, comments, validation, skill/model selection, agent pre-filtering, browser extensions, semantic search, image search, live meeting classification, constrained chatbots, icon selection, dynamic page composition and discovering new use cases.

The transferable engineering pattern is **bounded selection over an explicit candidate set**. Most examples are product/business applications, not software-engineering platform requirements. This guide adapts the patterns that improve agent orchestration, repository/Brain retrieval, engineering operations and developer tooling; it does not recommend implementing every demo.

The transcript's model speed, cost, accuracy, throughput and benchmark figures are speaker-reported examples. They are not verified performance guarantees and must not be copied into pricing, capacity or roadmap assumptions. The transcript's spelling and identity of "Jev", model aliases, provider endpoints, and the mentioned OpenAI decision API must be checked against current official provider documentation before implementation. PR #163 records a dated AvalAI catalog snapshot and a contract baseline; it does not prove a live runtime integration.

## 3. Where this belongs

| Concern | Canonical owner | Decision-model responsibility |
|---|---|---|
| Skill identity, metadata and installation | Agent Intelligence / skill registry / installer | Rank a bounded list of already registered skills; never create or install one |
| Agent roles and capabilities | Agent Intelligence | Recommend a role/profile compatible with the task |
| Task lifecycle, ownership and approval | Engineering OS | Supply authorized task facts; do not mutate task state |
| Runtime/provider/model selection and dispatch | AI Coding Hub and existing routing policy | Return advisory candidate/ranking signals |
| Account, billing and entitlement | P8/P9 and Hub policy | No authority; cannot infer access from plan labels |
| Usage, retries and recovery | P7/Q5 and Hub | No authority to create quota or retry permission |
| Runtime compatibility and concurrency | P6/P13 evidence | No authority to invent support or raise concurrency |
| Brain knowledge and provenance | Global Brain / Project Brain | Classify or rank scoped, authorized metadata |
| Quality and acceptance | Existing golden-task/evaluation and verifier | Supply evaluation labels; cannot approve its own correctness |

Keep the provider-neutral decision contract in the existing decision-engine workstream. Provider-specific transport adapters must remain replaceable.

## 4. Recommended decision path

```mermaid
flowchart TD
  A[Incoming task or event] --> B[Deterministic normalization and scope checks]
  B --> C[Retrieve authorized candidate skills and capabilities]
  C --> D[Decision model: constrained choice or score]
  D --> E[Schema, candidate and confidence validation]
  E --> F{Signal usable?}
  F -->|No| G[Deterministic fallback or human review]
  F -->|Yes| H[Existing policy and eligibility gates]
  H --> I{Dispatch permitted?}
  I -->|No| G
  I -->|Yes| J[Existing Hub router and bounded agent run]
  J --> K[Independent verification and outcome evidence]
  K --> L[Evaluation set and policy calibration proposal]
```

The decision model must never dispatch directly. The Hub's deterministic policy performs the final routing and permission checks after receiving a valid advisory signal.

### Request preparation

1. Normalize the task/event into a small, explicit feature object. Exclude secrets, irrelevant transcript history and private data outside the authorized scope.
2. Apply deterministic filters first: project scope, allowed skills, runtime availability, task state, permissions, billing mode, account entitlement and capacity.
3. Build a compact candidate set from canonical registries. A model must not invent a skill, agent, provider, model ID, tool, workflow or permission.
4. Ask one independent, bounded decision question per decision request. If a later choice depends on an earlier answer, perform a second request after validating the first.
5. Version the prompt/rubric, candidate list, schema, provider adapter and model alias used for the decision.

### Response handling

1. Validate the response against the existing decision-engine JSON Schema and the exact requested primitive/type.
2. Reject unknown candidate IDs, malformed values, non-finite scores, out-of-range scores and incompatible model aliases.
3. Treat missing probability-map entries as missing, not as zero. Do not invent a complete distribution.
4. Calibrate confidence on a labeled validation set. A raw model score is not automatically a calibrated probability.
5. Apply deterministic policy and risk floors. Low confidence, disagreement, missing evidence or a high-impact decision must fall back or require a human.
6. Record the decision, provenance, latency, adapter/model version and downstream outcome without storing sensitive raw content unnecessarily.

## 5. High-value engineering use cases

### 5.1 Skill selection

Use the existing Agent Intelligence capability resolver and skill registry as the source of candidates.

- Deterministically filter skills by task domain, detected stack, workflow stage, declared dependencies and compatibility.
- Give the decision model a compact list of candidate IDs and concise descriptions, not an unrestricted request to invent skills.
- Return ranked candidate IDs and a bounded score/choice.
- Load only the selected skill and its declared references using the existing progressive-disclosure mechanism.
- If the result is ambiguous, load the top few candidates for deterministic metadata comparison or ask the coordinator/human. Do not silently install missing skills.
- Measure top-1 and top-k accuracy, unnecessary skill loads, missed required skills, context tokens and task acceptance.

This is the most direct adaptation of the video's skill-router example. It should be evaluated against the current deterministic resolver before replacing any existing behavior.

### 5.2 Model and agent-role routing

Use a decision model only to rank candidate execution profiles after deterministic eligibility filtering.

- Candidate inputs come from runtime-verified provider/model capabilities, task requirements, role constraints, current account entitlement, billing mode and capacity evidence.
- The decision model may recommend a candidate or task complexity class.
- Existing policy still enforces role-to-model requirements, subscription/API separation, budget reservations, usage freshness, tool compatibility, concurrency and risk floors.
- A model recommendation cannot switch accounts, rotate identities, pool quotas, authorize paid API fallback, raise budgets or expand concurrency.
- Escalation remains evidence-driven. Environment, missing-context and tool failures are not automatically model-quality failures.

Reuse Phase 11 and P8/P9/P13. Do not add a second routing policy or duplicate provider catalog.

### 5.3 Agent-event and inbox triage

Use cheap constrained classification before expensive reasoning for high-volume, low-risk events such as issue notifications, CI failures, code-review comments, dependency alerts and support-like engineering requests.

Possible labels include `needs_action`, `informational`, `duplicate_candidate`, `security_sensitive`, `blocked`, and `human_review`. Labels must be defined by the owning workflow, not globally assumed.

- Only send actionable items to a reasoning agent.
- Route security, data-integrity, production and ambiguous events to human review.
- Preserve the original source reference and event identity for traceability.
- Deduplicate deterministically where possible; model similarity is not permission to discard an event.
- Do not let classification auto-close issues, merge PRs, deploy, or change task state.

### 5.4 Brain and repository semantic retrieval

The video suggests meaning-based search and automatic backlinks. Apply this selectively:

- Reuse the Brain's authorized lexical/semantic/GraphRAG retrieval pipeline and provenance.
- Use constrained ranking for small candidate sets such as paragraphs, notes, ADRs, symbols or documentation sections.
- Generate captions or metadata only when the source has no useful searchable metadata and the ingestion policy permits enrichment.
- Treat generated backlinks as proposals. Verify target identity, scope, source provenance and link validity before persisting.
- Never let a model-generated semantic match bypass authorization or expose another project's knowledge.
- Evaluate retrieval against a golden query set using recall@k, precision@k, reciprocal rank, stale-link rate and source attribution.

Do not create a second vector store, graph database or memory index for this feature.

### 5.5 Meeting, issue and review classification

A decision model can classify already-authorized text fragments into known categories such as decision, action item, risk, question, test failure or review finding.

It must not be treated as a transcript authority. Preserve the source location and timestamp/reference; let a reasoning agent or human resolve ambiguous items. A proposed action item does not become an Engineering OS task until the existing task-creation and approval rules accept it.

### 5.6 Pre-approved component and workflow selection

The video's icon and page-composition examples map to selecting from existing design-system components, approved workflow templates or code-generation templates.

- The candidate library is versioned and allowlisted.
- Selection does not generate arbitrary code or alter security boundaries.
- The selected component must satisfy accessibility, responsive behavior, design tokens and project conventions.
- UI output still passes normal visual, functional, accessibility and build verification.

## 6. Pattern mapping of all 19 video examples

| Video example | Engineering-platform interpretation | Adoption |
|---|---|---|
| 1. Spreadsheet categorization | Classify structured engineering records into an explicit taxonomy | Optional; workflow-specific |
| 2. Customer inquiry triage | Triage issues, CI alerts and engineering intake | Recommended where volume justifies it |
| 3. Competitor ad analysis | Classify approved external technical/vendor research | Not core platform scope |
| 4. Video clipping | Rank meeting/demo/incident highlights | Optional knowledge workflow |
| 5. Customer profiling | Prioritize technical debt, service health or project risk using governed metrics | Optional; deterministic metrics remain primary |
| 6. Backlinks | Propose links between Brain notes, ADRs, docs and code references | Recommended as a gated Brain enrichment |
| 7. Buyer comment detection | Identify actionable requests in authorized feedback channels | Optional; product workflow |
| 8. Validation set | Labeled golden examples and calibration | Mandatory for production decisions |
| 9. Skill selection | Select registered skills for the task | High priority pilot |
| 10. Model selection | Rank eligible runtime/model candidates | High priority pilot after deterministic filtering |
| 11. Agent pre-filter | Filter events before expensive agent reasoning | High priority for measurable high-volume queues |
| 12. Browser extension feed filtering | Developer-tool noise triage | Optional; do not add a browser extension solely for this |
| 13. Semantic page search | Search Brain/docs/repository content by intent | Recommended through existing retrieval |
| 14. Image search by meaning | Search diagrams/screenshots/media via approved metadata | Optional Brain/media capability |
| 15. Live sentence classification | Classify meeting/incident streams into known labels | Future; requires privacy and latency review |
| 16. Narrow chatbot without generative calls | Exact/semantic retrieval and constrained answer selection over a bounded corpus | Optional; do not claim general conversational reasoning |
| 17. Icon selection | Select from approved design-system assets | Application-level optional capability |
| 18. Dynamic page composition | Select pre-approved templates/components from explicit visitor/task context | Application-level optional capability |
| 19. Discover use cases | Mine prior workflow events for repeated classification opportunities | Future research/analytics; require human review |

The transcript's business-specific use cases (ads, buyer intent, customer churn, social comments) are not reasons to add marketing/sales skills or language-specific packs to this generic engineering template.

## 7. Confidence, abstention and human escalation

Do not adopt a universal threshold such as 60% from the video. Thresholds depend on the class distribution, calibration quality and cost of false positives/negatives.

For each decision rubric:

- Define the allowed labels and their operational meaning.
- Build a representative labeled dataset from the real target workflow, with sensitive content removed or access-controlled.
- Split training/prompt-tuning examples from held-out evaluation examples.
- Measure per-class precision, recall, F1, confusion matrix, coverage/abstention, calibration error, latency and cost.
- Weight errors by consequence. A false negative for a security incident is not equivalent to a wrong documentation skill.
- Choose thresholds against an explicit risk/coverage target and document the owner who approved them.
- Route uncertain, out-of-distribution, conflicting or high-impact cases to deterministic fallback or a human.
- Re-evaluate after changes to model alias, provider, rubric, candidate inventory, prompt, schema or task distribution.

Confidence is advisory. Risk policy can require human review even when the model reports high confidence.

## 8. Evaluation and rollout

### Phase D0 — Contract audit

- Inspect PR #163's merged schemas, fixtures, validators and workflow on current `main`.
- Inspect the canonical decision-engine contract, provider registry, Agent Intelligence resolver, Phase 11 routing policy, P8/P9 entitlement rules, P7/Q5 usage, P13 capacity and golden-task harness.
- Identify which parts are already implemented and which remain planned; do not infer runtime readiness from schema presence.
- Confirm current official provider documentation, exact API surface, model aliases, billing, privacy, rate limits and data-retention terms.

### Phase D1 — Offline labeled evaluation

- Select one low-risk task: skill selection or engineering-event triage.
- Create a versioned, representative labeled dataset with clear label definitions and adjudicated disagreements.
- Run the decision model offline and compare it with the existing deterministic baseline.
- Record false positives, false negatives, abstentions, latency, per-decision cost and downstream impact.
- Keep all fixtures synthetic or sanitized; no credentials or private Brain content enter the public template repository.

### Phase D2 — Shadow mode

- Run decisions alongside the existing resolver/router without changing dispatch.
- Compare decisions with the current system and human-reviewed outcomes.
- Capture disagreements and failure categories.
- Do not alter task state, permissions, account selection, billing or agent execution.

### Phase D3 — Bounded opt-in integration

- Enable one decision type behind a feature flag for a limited, low-risk workflow.
- Preserve deterministic fallback and human review.
- Keep provider calls, spend and rate limits disabled by default until separately approved.
- Record adapter/model/rubric versions and outcome evidence.

### Phase D4 — Expand only on evidence

- Add additional use cases one at a time.
- Require an owner, dataset, risk analysis, fallback, rollback and measurable improvement for each.
- Disable the feature if quality regresses, evidence becomes stale, provider behavior changes or cost/latency exceeds its budget.

## 9. Operational, security and privacy requirements

- Decision-model inputs are untrusted data. Prompt injection in issue text, source comments, documents or transcripts must not alter system instructions or candidate allowlists.
- Never include secrets, access tokens, private keys, raw account snapshots or unrelated personal Brain data.
- Enforce project and data scope before retrieval and before any model call.
- Use bounded request sizes, timeouts, retries, rate limits and concurrency.
- Validate every response locally; model output is not executable policy.
- Keep decision logs minimal and privacy-safe: task/event reference, decision type, candidate-set version, model/adapter/rubric version, result, calibrated confidence band, latency, validation status and downstream outcome.
- Separate subscription consumption from API billing. No silent paid fallback.
- Do not automatically install skills, plugins, CLIs, packages or providers.
- Human approval remains mandatory for permission changes, destructive actions, production operations, merges, releases and deployments.

## 10. Implementation boundaries and rollback

The public template repository owns reusable contracts, documentation, synthetic fixtures, policy examples and validators. The AI Coding Hub owns live adapters, provider secrets, dispatch, feature flags, budgets, logs and operational state. Global Brain owns approved knowledge metadata and provenance. Project-specific candidate sets and labels belong to the relevant Project Brain or application repository.

Rollback must be a feature-flag disablement of the decision-assisted path. The existing deterministic skill resolver, router, intake workflow and Brain retrieval must continue to work without the decision provider. Do not make the decision service a required runtime dependency for core engineering operations.

## 11. Acceptance criteria

A future implementation is accepted only when:

- [ ] Existing decision-engine, skill, routing, entitlement, usage, capacity and evaluation contracts were inspected and reused.
- [ ] The chosen decision type has a bounded candidate set and versioned label/rubric definition.
- [ ] A representative, held-out labeled evaluation set exists with documented provenance and privacy handling.
- [ ] Schema validation rejects malformed outputs and unknown candidates.
- [ ] Confidence calibration, abstention and risk-based escalation are measured and documented.
- [ ] Deterministic policy remains the final authority; the model cannot grant permissions or dispatch on its own.
- [ ] Shadow-mode evidence demonstrates improvement over the existing baseline without quality regression.
- [ ] Provider billing, runtime capability, privacy and rate limits are verified before live activation.
- [ ] Feature flag, deterministic fallback, monitoring and rollback are tested.
- [ ] Independent review and human approval are complete.

## 12. Future-agent handoff

The implementation agent must proceed in this order:

1. Read this guide and the canonical documents listed in Sections 3 and 8.
2. Inspect current `main`, all relevant open/closed PRs and existing decision-engine code before editing.
3. Produce an implementation status table: implemented, partial, documented, planned, blocked, with file/test evidence.
4. Select only one pilot use case and justify it using expected volume, risk, labeled-data availability and baseline cost/latency.
5. Write an ADR if the pilot changes provider, runtime, privacy or dispatch boundaries.
6. Implement offline evaluation first; do not enable live dispatch in the same change.
7. Add tests for invalid output, unknown labels, partial probability maps, low confidence, stale capability evidence, injection-like input, timeouts, provider failure and deterministic fallback.
8. Obtain independent review; ask for explicit human approval before enabling paid API use or any consequential action.
9. Report exact commands, test results, model/provider versions, dataset provenance, measured quality/latency/cost and remaining gaps. Never claim savings or production readiness from transcript figures.

## References

- Existing decision-engine contracts: merged [PR #163](https://github.com/Sohrabnazari/ai/pull/163)
- Cost-aware provider routing: [docs/cost-aware-multi-provider-agent-routing.md](cost-aware-multi-provider-agent-routing.md)
- Agent Intelligence: [docs/agent-intelligence-architecture.md](agent-intelligence-architecture.md)
- Claude subscription orchestration: [docs/claude-subscription-orchestration-architecture.md](claude-subscription-orchestration-architecture.md)
- Discussion traceability: [docs/ai-native-discussion-to-implementation-map.md](ai-native-discussion-to-implementation-map.md)
