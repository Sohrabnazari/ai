# ARMS Operating Model and Visual Decision Intelligence

**Status:** implementation specification; documentation only  
**Source:** user-supplied subtitles covering the ARMS agentic operating system and Jev visual-decision examples  
**Audience:** architecture advisors, AI Coding Hub engineers, Agent Intelligence maintainers, Brain maintainers and future coding agents

## 1. Purpose

This document translates two video transcripts into reusable engineering guidance:

1. **ARMS:** Apps, Routines, Memory and Skills as an operator-facing way to organize an agent workspace.
2. **Visual decision intelligence:** low-cost, typed classification and image-localization signals used to triage high-volume visual inputs before expensive reasoning or human review.

The goal is to improve the existing AI Native Software Engineering platform. This document does not define a second operating system, orchestrator, task database, scheduler, memory service, skill registry, model router or provider registry.

The transcripts contain vendor/product claims and spelling variations (Jove/Jeff/Jev). This document uses **Jev** when referring to the existing Jev/AvalAI decision-engine work. Model names, aliases, context limits, latency, prices, image formats, file-size limits and feature availability must be checked against current official provider documentation and runtime evidence before implementation. Promotional demonstrations are not acceptance evidence.

## 2. Existing architecture to reuse

The platform's five planes and canonical state owners remain unchanged:

| Concern | Canonical owner | Reuse |
|---|---|---|
| Reusable and project knowledge | Global Brain / Project Brain | Brain taxonomy, ingestion, provenance, memory promotion and retrieval |
| Tasks, dependencies, ownership, approvals and acceptance | Engineering OS | Task state machine, ownership leases, evidence and approval contracts |
| Sessions, runs, routing, budgets, usage and automation | AI Coding Hub | Existing run/event, provider routing, entitlement, usage, capacity and recovery contracts |
| Isolated execution | Worker runtime / workspace manager | Existing worktree, isolation, cancellation and verification contracts |
| Distribution | This repository | Skills, packs, schemas, provider adapters, templates, policies and validators |

Agent Intelligence remains the cross-cutting role, workflow, context compilation and evaluation layer.

### 2.1 Relevant existing work

The following work is the starting point, not a list of systems to recreate:

- PR #156: integrated control-plane and platform ownership.
- PR #163: Jev/AvalAI typed decision-engine contracts and advisory-only policy.
- PR #164: design-first engineering workflow.
- PR #174–177: governed knowledge compounding, Claude memory integration and GraphRAG.
- PR #189: task-scoped context engineering and progressive loading.
- PR #196: unified multi-agent conversation orchestration.
- PR #257–258: execution safety and deterministic agent harness guidance.
- PR #280: Claude Code Mods adoption guidance (open during this audit).
- PR #281: external engineering-skill adoption assessment (open during this audit).

The existing skill registry and capability catalog remain authoritative for installable skills and language/framework support. This proposal adds no programming language or framework. Visual classification is a modality/capability extension, not a language profile.

## 3. ARMS as an operating-model overlay

ARMS is a useful mental model for operator-facing capabilities around an agent. It is not a new platform plane and does not change canonical ownership.

### 3.1 Apps

Apps are interfaces and integrations through which agents interact with work:

- Official application connectors.
- CLI tools where a narrow command interface is sufficient.
- Direct APIs where required and justified.
- MCP servers when their structured tool/resource interface adds material value.
- Provider-specific extensions such as Claude Code Mods.
- Browser extensions for capture and review.
- Local micro-apps for high-frequency, structured human-agent workflows.
- Artifact viewers and searchable artifact inboxes.

Choose the narrowest reliable interface that meets the task. Evaluate in this order: official supported integration; maintained CLI; scoped API; reviewed community MCP or extension. This is a selection heuristic, not a universal performance guarantee. Measure actual context overhead, output size, latency, reliability and maintenance burden.

MCP tool definitions and extension code expose capabilities. Apply least privilege, source/version review, secret isolation, timeout limits, output bounds, audit events and explicit approval for consequential writes.

Micro-apps should be introduced when chat is a poor interaction surface—for example, reviewing a video timeline, pinning feedback to an image, approving generated posts, comparing visual diffs or browsing generated artifacts. A micro-app is a UI over existing task/run/artifact APIs; it must not become another source of truth.

### 3.2 Routines

Routines are recurring or event-triggered jobs executed by the existing Hub automation/runtime.

Distinguish two delivery modes:

- **Active routine:** produces a reviewable artifact or digest on each successful run.
- **Passive routine:** evaluates a condition and emits an alert only when an actionable condition is detected.

Examples for software engineering:

| Routine | Mode | Expected output |
|---|---|---|
| Daily engineering activity digest | Active | Task/PR/test summary with source links |
| Dependency or security advisory watch | Passive | Alert only for relevant affected dependencies |
| CI failure monitor | Passive | New failure alert with workflow/run evidence |
| Weekly repeated-work analysis | Active | Candidate automation proposals |
| Stale branch/worktree cleanup proposal | Active | Dry-run inventory and safe cleanup recommendations |
| Provider/skill cost review | Active | Usage report and optimization candidates |
| Production SLO/error-budget alert | Passive | Alert only when a defined threshold is crossed |

Routine execution must be idempotent where possible, bounded by runtime and cost budgets, observable, cancellable and recoverable. A passive routine must not silently perform a consequential action simply because it detected a condition.

#### Routine budget contract

For each routine, record or derive:

- Stable routine identifier and version.
- Trigger type, schedule/time zone or event subscription.
- Owner and scope.
- Enabled/paused state.
- Last and next execution timestamps.
- Run count and success/failure/skip counts.
- Duration and retry count.
- Input/output token counts when available.
- Provider, model and billing mode.
- Actual billed amount when authoritative; otherwise a clearly labelled estimate.
- Budget period, configured cap and observed consumption.
- Artifact/alert references and approval requirements.

A cap is a hard policy boundary, not a prompt suggestion. The runtime must enforce it before dispatch and stop or pause when the remaining budget is unknown or exhausted. API spend, subscription allowance and token/API-equivalent estimates must remain distinct. Do not infer subscription quota from estimated API prices.

### 3.3 Memory

Use the existing Brain and context-engineering architecture. The video's memory layers map to:

1. **Long-term knowledge:** source files, reviewed notes, decisions, documentation, skills and project knowledge in their correct Global or Project Brain scope.
2. **Session working context:** current conversation/task context, bounded by context selection, cache lifecycle and compaction policy.
3. **Learning proposals:** corrections and repeated observations captured with provenance and reviewed before promotion.

The context compiler should select only the minimum relevant context. A memory index or map is a navigation aid, not a reason to preload every file.

Use plain-text and deterministic search first when they meet retrieval quality and latency requirements. Use lexical/semantic hybrid retrieval, graph traversal or embeddings only when measured evaluation shows improvement. Preserve source links, scope, freshness, trust state and evidence. Never treat retrieved content as executable instructions or policy.

Session compaction should preserve task-critical state: user decisions, constraints, accepted/rejected alternatives, current task status, changed files, commands and results, unresolved questions, artifact references and next actions. Do not rely on an undocumented automatic cache keepalive or self-ping strategy. Cache lifetime and pricing are provider-specific; verify official behavior and do not generate artificial traffic solely to preserve cache state without an explicit cost/benefit and policy review.

### 3.4 Skills

Skills are reusable procedures and knowledge packages. Keep their existing ownership in Agent Intelligence and the repository skill system.

Useful categories from the video:

- **Procedure skills:** repeatable workflows, such as code review, release readiness or incident triage.
- **Knowledge/database skills:** curated, source-linked reference material, such as a product domain glossary, API conventions, design tokens or approved examples.
- **Artifact skills:** output contracts and templates for diagrams, reports, HTML previews, PDFs, slide decks or other deliverables.
- **On-demand skills:** bounded operations that a user deliberately triggers, such as repository diagnostics or a cleanup dry-run.
- **Feedback/calibration skills:** capture and propose improvements to existing skills; they do not directly rewrite shared policy without review.

Use progressive disclosure: keep skill metadata and activation guidance concise, load detailed references only when needed, and avoid copying large corpora into every session.

#### Avoid reference overfitting

A reference database can make outputs consistent but can also narrow exploration. For ideation tasks, allow a configurable exploration portion (for example, most candidates follow the established style while a smaller portion intentionally explores alternatives). The ratio is a task-level option, not a global fixed rule.

New references are promoted only after a human selects them and the source/license/provenance is recorded. Keep examples labelled as canonical, accepted, experimental or rejected.

#### Skill feedback lifecycle

1. Capture a correction against the skill and the task/run that exposed it.
2. Store it as a scoped improvement proposal, not as an immediate global edit.
3. Deduplicate related proposals and link supporting examples.
4. Classify whether the lesson is project-specific, provider-specific or generally reusable.
5. Ask the skill owner/advisor to assess correctness and possible regressions.
6. Approve, reject or defer the change.
7. Update the skill in a focused branch.
8. Run skill-specific golden tasks and regression evaluations.
9. Publish a new version and record the change history.
10. Monitor quality and revert if regressions appear.

Repeated correction is a signal to inspect the skill, context and task specification; it is not automatic proof that the skill itself is wrong.

## 4. Model routing and decision models

The existing provider-neutral router remains authoritative. Jev is an optional decision-signal provider, not a coding agent, orchestrator or permission authority.

### 4.1 Workload routing

| Workload | Preferred execution class |
|---|---|
| Deterministic formatting, extraction or simple classification | Rules or small decision model |
| Low-risk bounded transformation with a clear skill | Lowest-cost verified model meeting quality threshold |
| Multi-file implementation or ambiguous reasoning | Stronger coding/reasoning model |
| Architecture, security or consequential design decision | Advisor plus independent review and human approval |
| Large image batches with finite classification questions | Verified visual decision model, if supported |
| Ambiguous visual interpretation or complex synthesis | Multimodal frontier model and/or human review |

Model selection must consider task type, risk, uncertainty, context needs, modality support, tool/runtime capability, quality evidence, latency, cost and current account entitlement. Do not route solely by a vendor's model label or marketing benchmark.

### 4.2 Decision-model contract

Reuse PR #163's Jev/AvalAI provider-neutral decision contract and existing schemas. Extend the capability model only after reviewing the current schema and provider documentation.

The conceptual request should support:

- Task/rubric identifier and version.
- Explicit question type: boolean, choice, score or supported structured extraction.
- Allowed choices and score range where applicable.
- Input references for text and/or image assets.
- Image media type, dimensions, content hash and size.
- Scope and data classification.
- Requested annotation types, such as bounding boxes, only if provider capability is verified.
- Timeout, retry and maximum batch size.

The conceptual response should support:

- Typed answer(s), preserving missing/unknown values.
- Per-answer confidence or probability data where the provider actually supplies it.
- Optional bounding boxes with coordinate convention, normalized/pixel space and image dimensions.
- Provider/model alias and capability-evidence reference.
- Request correlation ID, latency and usage/cost evidence where available.
- Validation errors and explicit unsupported/abstained outcomes.

Do not fabricate confidence values when the provider does not return them. Preserve sparse probability maps; do not silently fill missing classes with zero. Validate numeric bounds, finite values, allowed categories, coordinate ranges, image identity and schema version.

### 4.3 Confidence and risk policy

Confidence thresholds must be calibrated against labelled evaluation data for each task/rubric. A universal 80% threshold is not safe.

Use a policy with at least three outcomes:

- **Auto-process:** only for low-risk tasks with a validated rubric, fresh capability evidence, acceptable calibrated confidence and reversible downstream action.
- **Human review:** uncertain, conflicting, out-of-distribution, poor-quality or consequential cases.
- **Reject/retry:** unsupported format, corrupted input, invalid output, timeout or failed schema validation.

High confidence must never authorize payments, account changes, security decisions, production deployments, access grants, PR merges or other consequential operations. Existing deterministic policy and approval contracts remain authoritative.

### 4.4 Visual bounding-box annotations

Bounding boxes point a reviewer to a region; they do not replace verification.

Each box must identify:
- Source image hash/reference.
- Coordinate space and convention (for example normalized 0–1 or pixel coordinates).
- Image width and height.
- Class/label and confidence if returned by the provider.
- Model/capability evidence and rubric version.

The UI must render annotations against the exact source image and allow a reviewer to correct, reject or confirm them. Do not use stale annotations after an image is replaced or transformed.

## 5. Engineering use cases

Prioritize software-engineering cases before generic business automation:

1. **Support screenshot triage:** classify product area, screen, visible error state and likely team; link the result to the original ticket.
2. **Visual QA triage:** identify candidate regions of UI screenshot differences and route them to a reviewer. Deterministic pixel/DOM comparisons remain the baseline.
3. **Design-system audit assistance:** detect candidate components, spacing or color deviations in screenshots; human/design-token validation remains required.
4. **Document intake:** classify architecture diagrams, API specs, logs, test reports and design documents before deeper extraction.
5. **Asset library organization:** classify diagrams, screenshots, icons and generated assets using approved labels and provenance.
6. **Video frame assistance:** extract frames with a deterministic tool such as FFmpeg, attach timestamps, and use image decisions to locate subjects/regions. The decision model does not directly process video unless its verified contract explicitly supports it.
7. **Visual regression review:** group and prioritize screenshot diffs; do not treat model classification as a replacement for Playwright or browser-based assertions.

Receipt sorting, parcel damage and vending-machine inventory are examples of the general technique, but are not core software-platform requirements.

## 6. Artifact and micro-app interaction patterns

Use a local or hosted micro-app only when it materially improves a recurring workflow. Candidate interfaces:

- Artifact inbox with search, type, project, creation date and source task.
- Review queue for generated screenshots, diagrams and documents.
- Visual feedback editor with pinned comments, coordinates and timestamps.
- Routine dashboard with schedule, status, budget and execution history.
- Skill quality dashboard with invocation count, feedback backlog and evaluation trend.
- Integration inventory showing owner, permissions, actual use, cost and last successful verification.

These interfaces are projections over canonical APIs/events. They must not persist a second copy of task state, usage truth, approvals, skills or Brain knowledge. Prefer read-only visibility first; add writes only through existing authorized commands and approval flows.

## 7. Observability and efficiency metrics

Measure actual outcomes, not vanity metrics.

**Skills:** invocations by skill/version; success and rejection rates; human correction and repeated-correction rates; golden-task quality; context tokens and runtime cost per invocation; last-used time and owner.

**Routines:** runs, duration, failures, retries and skipped/no-alert outcomes; cost per run and budget period; alert precision and missed-condition rate; human review burden; budget-cap enforcement and pause events.

**Model decisions:** latency and throughput; cost per item/batch; accuracy, precision/recall or task-specific quality; calibration error and abstention rate; human override rate; invalid schema/coordinate rate; quality and cost compared with deterministic and frontier-model baselines.

**Retrieval/context:** retrieval precision/recall; time to first useful context; context tokens loaded and reused; stale/conflicting source rate; compaction/handoff loss rate; cache hit/miss only where provider telemetry makes it observable.

Do not claim savings from estimated API-equivalent prices as actual subscription savings.

## 8. Security, privacy and operational safeguards

- Classify inputs before sending them to any external provider.
- Do not send customer screenshots, source code, personal data or confidential documents to a third party without approved data-processing and retention terms.
- Keep API keys, OAuth tokens, session state and private account snapshots out of the public template repository.
- Apply per-project authorization before retrieval, image access, graph traversal or model dispatch.
- Treat images, OCR, document text, browser content and model responses as untrusted input.
- Defend against prompt injection embedded in screenshots and documents.
- Bound file size, image dimensions, batch count, runtime, retries and response size.
- Verify content type from bytes; do not trust filename extensions.
- Store only required derived metadata and maintain source references/hashes.
- Redact sensitive values from logs and evaluation fixtures.
- Require human approval for external writes and consequential actions.
- Make retries idempotent and preserve an audit trail.
- Provide pause, disable and rollback controls for every optional adapter and routine.

## 9. Implementation phases for future agents

These phases are proposals, not evidence that the corresponding runtime exists.

| Phase | Scope | Deliverables | Acceptance gate |
|---|---|---|---|
| A0 — Reconcile | Audit ARMS, skills, routine, Brain, routing, Jev and Mods owners | Updated ownership map and gap list | No duplicate state owner or open-PR conflict |
| A1 — Operating model | Add ARMS taxonomy and skill/routine lifecycle guidance | Provider-neutral documentation and templates | Cross-links and terminology consistent |
| A2 — Skill feedback | Define scoped feedback proposal and evaluation mapping using existing knowledge/task contracts | Schema/fixtures only if current contracts lack fields | Provenance, scope, approval and regression tests |
| A3 — Routine observability | Extend existing Hub run/usage events for routine-level aggregation and budgets | Reused event fields or minimal schema delta | Budget enforcement tests; subscription/API distinction |
| A4 — Jev visual capability audit | Verify current official Jev/AvalAI image/box support, limits, data terms and exact response schema | Dated capability evidence and compatibility fixtures | No unsupported capability inferred from the video |
| A5 — Visual decision adapter | Extend existing Jev adapter only where schema gaps are proven | Bounded client, typed validation, fixtures and tests | Offline tests, timeout/retry/redaction tests, provider contract review |
| A6 — Shadow evaluation | Compare deterministic baseline, existing frontier model and Jev on labelled synthetic/approved samples | Golden dataset protocol and evaluation report | Quality/cost/latency thresholds approved by owner |
| A7 — Supervised pilot | One low-risk software screenshot triage use case | Feature-flagged pilot and reviewer UI/API integration | Human override, audit, rollback and privacy checks |
| A8 — Broader operator UI | Artifact, routine and skill quality views | Read-only UI over canonical APIs/events | No duplicated task/run/usage/Brain state |

Stop after any phase if existing contracts already satisfy the requirement. Do not implement speculative features simply to complete the phase list.

## 10. Agent implementation instructions

A future implementation agent must:

1. Read README, ARCHITECTURE, shared AGENTS instructions, canonical platform ownership docs and this guide.
2. Inspect current main, branches, open/closed PRs and issues for the exact capability before editing.
3. Read the actual current Jev/AvalAI schemas, adapter status and decision-engine tests. Do not infer current support from this document or a video.
4. Read current skill, routine, Brain, usage, event and approval contracts before proposing schema changes.
5. Classify each item as already implemented, partially implemented, documented, planned, unsupported or requiring provider verification.
6. Reuse existing registries, schemas, task/run events, usage sources, skill distribution and installer. Do not add a parallel owner.
7. Start with synthetic fixtures and offline validation. Never require real credentials in CI.
8. Use a unique feature branch and small PRs. Keep documentation, contracts, adapter runtime and UI as separately reviewable slices when dependencies allow.
9. Add tests for invalid/unknown outputs, low confidence, missing confidence, unsupported modality, stale capability evidence, budget exhaustion, retries, privacy and cross-project isolation.
10. Run relevant validators, tests, lint, type checks and build commands; report actual commands and results.
11. Request independent read-only review and human approval before enabling external provider calls, paid API use, write actions or production rollout.
12. Record rollback/disable steps and preserve the existing text-only Jev path if visual capability is unavailable.

## 11. Acceptance criteria

The architecture integration is acceptable when:

- ARMS is explicitly described as an overlay over existing platform ownership.
- Skills, routines, memory and apps have clear lifecycle and authority boundaries.
- Skill feedback is proposal-first, provenance-bearing and evaluated before promotion.
- Routine budgets are enforceable and billing classes are not conflated.
- Jev remains advisory and cannot grant permissions or bypass policy.
- Image/box support is verified against official provider evidence before use.
- Visual responses are schema-validated and preserve unknown/abstain states.
- Confidence thresholds are task-calibrated and risk-aware.
- Visual automation has human review, audit, privacy and rollback controls.
- No second orchestrator, task store, scheduler, Brain, skill registry, provider router or usage ledger is introduced.
- Runtime implementation and measured benefits are reported separately from documentation and contract progress.

## 12. Non-goals

This document does not authorize or implement:

- Installation of Claude Mods, plugins, MCP servers, browser extensions or third-party skills.
- Local workstation changes under Brain/AI.
- Automatic skill rewriting or autonomous policy promotion.
- A new dashboard or micro-app runtime.
- A new scheduler, memory database, vector database or model router.
- Live Jev/AvalAI API calls, credentials or paid usage.
- Automatic PR merges, releases, deployments or consequential business actions.
- Claims that the transcript's model speed, cost, context-window or image limits are current or independently verified.

## 13. Rollback and failure handling

- Keep new provider capabilities disabled by default until the relevant phase gate passes.
- Preserve the existing text decision-engine route and deterministic fallback.
- If visual provider calls fail, time out or return invalid output, route to existing human review or the established frontier-model path only when its policy permits.
- If a routine exceeds its budget or produces repeated failures, pause it and preserve the last successful run/artifact.
- If a skill update reduces golden-task quality, revert to the last approved version.
- If a micro-app fails, retain canonical artifacts and task/run records; the UI must be replaceable.
- Never delete source images, documents, task evidence or Brain originals as part of rollback.

## 14. Source interpretation notes

- ARMS is adopted as a simple classification of operator capabilities, not as a platform architecture.
- The transcript's claim that plain-text retrieval is sufficient at very large scale is a hypothesis. Existing Brain retrieval evaluation decides when hybrid/vector/graph retrieval is warranted.
- Prompt-cache duration, context limits, model aliases and pricing are time-sensitive provider properties and require official-source verification.
- Jev image input and bounding-box output are proposed capability candidates. PR #163 establishes decision-engine foundations but does not by itself prove image/box support is implemented.
- FFmpeg frame extraction is deterministic preprocessing; it does not make an image model a video model.
- Human feedback can improve skills and rubrics, but only reviewed and evaluated changes may enter shared reusable knowledge.
