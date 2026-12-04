# Decision Models and Agentic Operating-System Patterns

**Status:** implementation-agent guidance; documentation and architecture mapping only  
**Snapshot:** 2026-12-03  
**Sources:** user-supplied subtitles describing 19 Jev use cases and an Apps / Routines / Memory / Skills (ARMS) agentic operating system  
**Canonical owners:** Decision Engine, AI Coding Hub, Agent Intelligence, Engineering OS, Second Brain Core and project repositories

## 1. Executive decision

Adopt the useful patterns from both videos, but do not build a second agent operating system or another model router.

The repository already contains the foundations:

- **Jev/AvalAI decision contracts:** merged PR #163, including System One schemas, fixtures, offline validation and a provider profile.
- **Cost-aware routing:** `docs/cost-aware-multi-provider-agent-routing.md` and `docs/ai-runtime-routing-efficiency.md`.
- **Skills and capability resolution:** `registry/skills.json`, technology capability map, action tags, installer and skill catalog.
- **Agent roles and workflows:** Agent Intelligence, agent harness and Engineering OS task/evidence contracts.
- **Memory and retrieval:** Second Brain Core, memory integration, GraphRAG and context compiler guidance.
- **Apps and integrations:** provider adapters, CLI/API/MCP policies, event-driven hooks, Claude mods and local-first companion guidance.
- **Visual work surfaces:** design-system, visual feedback and artifact workflow documentation.

The missing value is a concise engineering adoption map connecting the video examples to these canonical owners, showing which jobs suit decision models, what must remain deterministic or generative, and how ARMS should be composed without duplicating platform state.

**Recommendation:** add decision-model calls as an optional, typed judgment capability behind the existing deterministic policy router. Use ARMS as an operating-model lens over existing components, not as a new subsystem.

## 2. What a decision model is—and is not

A decision model receives evidence and narrowly specified questions, then returns typed judgments such as:

- **Choice:** select one value from an explicit allowlist.
- **Score:** place evidence on an ordered, documented rubric.
- **Predicate / Noul:** estimate whether one precisely stated condition is true.

It is useful when the evidence is already available and the answer space is bounded. It is not the right component for writing explanations, generating code, inventing categories, conducting open-ended research, or deciding whether a consequential action is authorized.

### 2.1 Provider and transport boundaries

Do not treat similarly named APIs as wire-compatible.

| Provider surface | Request/evidence shape | Question primitives | Integration status in this repository |
|---|---|---|---|
| AvalAI native System One | `state` plus question-ID map | Choice, Score, Noul | Contract, schemas, fixtures and offline validator merged in PR #163; live runtime adapter remains future work unless new evidence says otherwise |
| AvalAI Decisions API | OpenAI Decisions-compatible `input` and question array | Choice, Score, Predicate | Documented by AvalAI; separate transport adapter required |
| OpenAI Decisions API | `input` and question array | Choice, Score, Predicate | Public API documented as generally available; no adapter is claimed by this document |

The current OpenAI guide identifies `gpt-6-luna` as its supported Decisions model at the time of this snapshot. Its stated comparison is 10× faster than the Responses API. Do not repeat the video’s “200× faster / 400× cheaper” as a universal benchmark: latency and price depend on provider, model, input size, cache state, transport, workload and comparison baseline.

References:
- OpenAI Decisions guide: https://developers.openai.com/api/docs/guides/decisions
- AvalAI decision-model guide: https://docs.avalai.org/en/guides/decision-models
- AvalAI System One reference: https://docs.avalai.org/en/api-reference/systemone
- AvalAI Jev announcement and alias snapshot: https://docs.avalai.org/en/news/2026-10-23-typesafe-jev-decision-models-added

The existing Jev System One contract remains authoritative for its endpoint. An OpenAI Decisions adapter must have its own request/response schema, fixtures, transport tests and provider profile. Do not change the Jev schema to accommodate another API.

### 2.2 Decision authority

The model returns a signal. Application policy decides what happens next.

The decision model must never:
- Grant tools, permissions, repository write access or credentials.
- Select an unregistered provider/model or bypass runtime compatibility and entitlement checks.
- Authorize shell commands, Git push, PR creation, merge, release, deployment or budget expansion.
- Replace deterministic arithmetic, exact counting, access checks, billing records, policy evaluation or source-of-truth data.
- Convert a model confidence/probability into a claim of calibrated accuracy.

The existing deterministic router remains responsible for eligibility, budgets, policy, approvals and dispatch. Human approval remains mandatory for consequential operations.

## 3. The 19 use cases mapped to engineering patterns

The following table translates the video’s examples into reusable software patterns. The model is optional: use it only where a measured decision call improves on deterministic rules or a smaller classifier.

| # | Video example | Decision-model fit | Engineering/application mapping | Required guardrail |
|---:|---|---|---|---|
| 1 | Categorize spreadsheet rows | Strong: Choice | Import classification, issue labels, data normalization suggestions | Only accept supplied categories; preserve original values and unknown rows |
| 2 | Triage customer inquiries | Strong: Choice + Score | Support-ticket queue, bug/feature/question routing | Tune thresholds on labeled examples; uncertain or high-impact cases go to a person |
| 3 | Analyze competitor ads | Strong for bounded tags | Product/market research metadata: format, CTA, funnel stage | Respect source terms and privacy; generative analysis still needs a text model |
| 4 | Find short-video clips | Strong for candidate ranking | Rank transcript segments or test candidates for relevance | Transcription, timestamps and media extraction are separate capabilities; humans approve edits |
| 5 | Profile customers / churn risk | Conditional: Score / Predicate | Prioritize accounts for customer-success review | Do not treat model output as a validated churn prediction; use verified business events and monitor bias |
| 6 | Create website/Second Brain backlinks | Conditional: candidate Choice / Score | Suggest related documents, ADRs, skills or code docs | Link only after target existence, scope, provenance and relevance checks; never auto-link from a weak score |
| 7 | Find buyers in social comments | Strong: Choice + Score | Lead-intent and support-comment triage | Respect platform terms, privacy and consent; human reviews lead qualification and outreach |
| 8 | Verify decision-model results | Essential evaluation pattern | Golden datasets for routing, search, risk and classification | Keep held-out data; report confusion matrix, precision/recall, calibration and threshold trade-offs |
| 9 | Select the right skill | Strong: Choice / reranking | Select among registered, compatible skills after retrieval | Candidate set comes from the skill registry; validate dependencies and project applicability |
| 10 | Select the right model | Strong as advisory signal | Recommend a model among policy-eligible runtime candidates | Deterministic entitlement, budget, capability and risk filters run before dispatch |
| 11 | Triage email for an agent | Strong: Choice / Predicate | Separate spam, reply-needed, receipt, alert and human-review queues | Never send, delete, forward or disclose based only on the model label |
| 12 | Filter browser/social feeds | Strong: Predicate / Choice | Optional content filtering and accessibility/personalization features | User-controlled, reversible, explainable; measure false-positive hiding |
| 13 | Search page content by meaning | Strong for reranking | Rank paragraphs, docs, code references or search candidates | Retrieve a bounded candidate set first; show matched evidence and preserve normal search |
| 14 | Search images by contents | Provider-dependent | Search indexed assets using captions, prompts, OCR or visual metadata | Store source metadata and model/provider provenance; verify actual image-input support per endpoint |
| 15 | Classify live meeting statements | Conditional: streaming Choice / Predicate | Extract decisions, action items, risks and questions from transcript segments | Transcript is evidence, not truth; deduplicate partial updates and require human confirmation of decisions |
| 16 | Narrow corpus chatbot without a generative LLM | Strong for candidate selection | Select the most relevant known lesson/document/FAQ entry | This is not “zero AI calls”: a decision model is still called. Use a template or retrieval result for the final answer |
| 17 | Select icons from user text | Strong: Choice | Choose a vetted icon, token, template or component ID | Return only registered identifiers; renderer validates the ID |
| 18 | Compose pages from existing components | Conditional: Choice / multiple judgments | Select approved page sections and design-system components | Deterministic renderer owns layout, escaping, accessibility and authorization; no generated executable markup |
| 19 | Discover new use cases | Useful as a prioritization aid | Analyze task telemetry and propose automation opportunities | Use minimized/aggregated telemetry; proposals require owner review and value measurement |

### 3.1 Selection rules

Use the following decision tree:

1. **Can deterministic code answer exactly?** Use deterministic code for arithmetic, exact matching, access control, entitlement, quotas, state transitions and authoritative database facts.
2. **Is the answer bounded and already represented in evidence?** Use a decision model for a fixed choice, one proposition or a declared ordered rubric.
3. **Is the answer missing because information must be found?** Retrieve first. A decision model may rerank a bounded candidate set, but it does not replace retrieval.
4. **Must the system create new language, code, plans or explanations?** Use an appropriate generative model after evidence and scope are assembled.
5. **Is the result consequential or ambiguous?** Route to deterministic validation, human review or both.

Do not use a decision model merely because it is inexpensive. Include the request overhead, retries, data preparation, evaluation, monitoring and downstream correction cost.

## 4. Decision-model evaluation contract

A validation set is mandatory before production routing or automation.

### 4.1 Dataset design

- Build representative, labeled examples from the target application—not only synthetic happy paths.
- Include ambiguous, short, malformed, adversarial, mixed-intent and out-of-scope examples.
- Include relevant languages and scripts. For this ecosystem, test Persian and English separately and in mixed-language inputs where the target application handles them.
- Keep a training/calibration set separate from a held-out evaluation set.
- Record dataset version, source, labeling method, reviewer and permitted use.
- Remove or redact personal/customer data unless an approved purpose and retention policy permits it.

### 4.2 Required metrics

Report per class and overall:
- Confusion matrix, precision, recall and F1.
- False-positive and false-negative rates for the actual downstream action.
- Coverage: fraction of inputs receiving an automatic decision.
- Abstention / human-review rate.
- Calibration quality where probabilities are used; do not assume vendor confidence is calibrated.
- P50/P95 end-to-end latency, timeout and error rates.
- Cost per 1,000 decisions and cost per independently verified successful workflow.
- Downstream correction, escalation and user-intervention rates.

Select thresholds from the cost of each error. A low-confidence billing or security decision should not share a threshold with a reversible content tag. Include an explicit `other` / `unknown` / `needs_review` path where the option set may not cover the evidence.

### 4.3 Shadow rollout and promotion

1. Run offline evaluation against a fixed dataset.
2. Run shadow mode alongside the existing workflow; do not let the model affect users or production state.
3. Compare decisions, latency, costs and downstream outcomes.
4. Review disagreements and update the rubric or evidence assembly—not just the threshold.
5. Run a limited, reversible pilot with explicit owner approval.
6. Monitor drift and regressions; automatically disable the adapter when validation, availability, budget or policy checks fail.
7. Promote only after independent review and a documented rollback path.

A model or alias update, prompt/rubric change, language change, input-schema change or provider/endpoint change invalidates prior evaluation evidence until the affected cases are rerun.

## 5. ARMS: map the operating model to existing platform owners

ARMS stands for **Apps, Routines, Memory and Skills**. It is a useful checklist for how agents reach tools and knowledge. It is not a new source of truth or a reason to create four new services.

| ARMS layer | Intended responsibility | Existing canonical owner / assets | What must remain separate |
|---|---|---|---|
| Apps | Connect agents to external systems and provide purpose-built work surfaces | Provider adapters, CLI/API/MCP integrations, local-first companion, micro-apps, browser extensions and mods | External business data remains owned by the external app; local UI is not workflow state |
| Routines | Run repeatable scheduled or event-triggered work | Automation/run scheduler in the runtime, event hooks, Engineering OS task contracts and Hub run telemetry | Do not create a second scheduler or duplicate task/run state |
| Memory | Retrieve the smallest authorized, relevant and current context | Second Brain Core, Project Brain, AgentMemory/context compiler, provenance and retrieval contracts | Instructions, durable knowledge, raw history, indexes and session context are different data classes |
| Skills | Load reusable procedures and domain knowledge when relevant | Existing skill registry, skills/, packs/, capability tags, installer and Agent Intelligence workflows | A skill is not a permission grant, task tracker, scheduler or model router |

### 5.1 Skills: four useful types

The video identifies useful patterns that fit the current skill system:

1. **Procedure skills:** repeatable SOPs such as code review, release readiness, database migration or media processing.
2. **Reference/database skills:** curated examples, domain rules, design references, API conventions or links to authoritative data. Keep source material versioned and provenance-aware; do not copy private project data into the generic template.
3. **Artifact skills:** instructions and reusable design tokens/components for producing reports, diagrams, HTML, PDFs, slides or other outputs. Keep the artifact source editable and validate exports.
4. **Self-triggered skills:** bounded operator-invoked actions such as repository diagnostics, cleanup plans or report generation. They still use explicit permissions and confirmation for destructive work.

Database/reference skills can overfit agents to old examples. Where ideation is the goal, separate evidence-based variants from explicitly exploratory “wildcard” variants. Do not let exploratory outputs silently become canonical references; require human selection and provenance before promotion.

### 5.2 Skill routing and lifecycle

- Retrieve candidate skills using task/domain tags, descriptions and technology evidence.
- Rerank only a bounded candidate set; do not send an unbounded skill corpus on every request.
- Validate provider compatibility, dependencies, trust, project fit and version before selection.
- Use the cheapest compatible model only when evaluation shows no material quality regression.
- Record selected skill/version, route reason, outcome and operator correction.
- Collect corrections in a review backlog. Apply skill changes in a separate, reviewable maintenance task.
- Version the skill and rerun its golden examples before promotion.
- Keep human approval for changes to shared skills and generic policies.

Do not build an independent skill registry or install every skill into every project. Use `registry/skills.json`, the existing installer and task-oriented installation guidance.

### 5.3 Routines: active, passive and budgeted

- **Active routine:** produces a reviewable artifact or digest.
- **Passive routine:** monitors a condition and alerts only when a threshold or event requires attention.
- **Routine proposal:** analyzes repeated manual work and suggests a candidate automation; it does not create or enable schedules automatically.

Every routine must define owner, trigger, input scope, output, idempotency key, timeout, retry policy, maximum run count, budget ceiling, data retention, alert behavior, failure handling and disable/rollback procedure.

Avoid notification overload. Prefer passive alerting when “nothing changed” is the normal result. Track cost and value per routine; cap expensive routines and disable those with no demonstrated value. A scheduled agent must not bypass the existing approval and task state machine.

### 5.4 Memory: layered navigation, not a giant prompt

Use the existing Second Brain and context-compiler design:

1. **Short index / entry map:** concise instructions and links to domain/project maps. Avoid loading the entire knowledge base into every session.
2. **Domain maps:** point to authoritative files, skills, ADRs, datasets and current project context.
3. **On-demand retrieval:** search the smallest relevant subset, preserve source IDs, scope, revision and trust state, then compile a token-bounded context package.
4. **Session context:** keep the current task’s decisions, open questions, changed files and verification evidence; compact with an explicit preservation checklist when needed.
5. **Raw session archive:** optional, immutable and access-controlled. Do not confuse transcript recall with reviewed durable memory.

Start with lexical search and explicit Markdown links where adequate. Add vector or graph retrieval only when a golden-query benchmark demonstrates a meaningful recall/precision improvement. All indexes remain rebuildable projections, not sources of truth.

The video’s claims about very large workspaces, plain-text retrieval and prompt-cache savings are examples, not universal sizing or cost guidance. Measure context tokens, cache behavior, retrieval quality and end-to-end task outcomes in the actual runtime.

### 5.5 Apps, connectors and micro-apps

Choose integration surfaces by required capability and operational cost:

1. Official first-party connector when it provides the required supported action and least-privilege scope.
2. Maintained CLI for compact, scriptable operations and predictable output.
3. Direct API adapter when the CLI is insufficient or a durable integration is needed.
4. MCP when resource/tool discovery, structured interaction or interoperability justifies its runtime/context overhead.

This is a preference order, not a universal performance law. Measure tool-schema overhead and returned payload size in each host. Do not assume every MCP server loads all tool definitions into every model context; behavior is host-specific.

Use purpose-built micro-apps when chat is a poor interface for repeated review or structured feedback—for example, visual diff review, artifact inboxes, approval queues, dashboards or timeline views. Reuse the existing design-system pack and component library. Keep the UI as a projection of authoritative records, not another task or approval database.

Browser extensions and editor mods are host-specific adapters. They must be separately reviewed for permissions, data collection, update source, compatibility and rollback. A local extension must not silently capture private page content.

## 6. Engineering architecture and data flow

A safe decision-enabled workflow should follow this sequence:

1. **Intake:** receive a canonical task/event with identity, scope, purpose and policy.
2. **Retrieve:** gather only authorized evidence and candidate skills/components/models.
3. **Pre-filter:** deterministic code removes ineligible providers, tools, actions and candidates.
4. **Decide:** call an enabled decision provider with a versioned rubric and bounded evidence.
5. **Validate:** validate schema, answer IDs, allowlisted values, numeric bounds, freshness and request identity.
6. **Policy:** combine the signal with deterministic policy, entitlement, budgets, risk and approvals.
7. **Execute:** delegate to the existing agent/runtime and isolated worktree or application service.
8. **Verify:** run independent validation and record evidence.
9. **Learn:** propose corrections to skills, memory or routine definitions; require review before promotion.

The decision service must not own task lifecycle, run state, durable memory, skill registry or approval records. Reuse the canonical owners named in the control-plane architecture.

## 7. Implementation plan for future agents

This document is an implementation specification, not proof that the described runtime exists.

| Phase | Deliverable | Acceptance criteria |
|---|---|---|
| P0 — audit and baseline | Confirm current Jev contracts, OpenAI Decisions docs, provider profiles, router, skill registry, memory, routine and app ownership | No duplicate router, scheduler, task store, skill registry or memory database; all assumptions and provider facts have dated sources |
| P1 — decision-provider abstraction | Define a provider-neutral typed decision interface while preserving separate Jev System One, AvalAI Decisions and OpenAI Decisions transports | Separate request/response schemas and fixtures; strict validation; no provider-specific payload leakage into domain policy |
| P2 — golden evaluation | Build representative labeled datasets for a small number of high-value engineering tasks | English/Persian coverage where relevant; held-out set; metrics, thresholds, failure cases and reproducible report |
| P3 — shadow routing | Add optional shadow evaluation to the existing router | No production behavior changes; decision logs are redacted; measured latency/cost/accuracy and disagreement report |
| P4 — bounded pilot | Enable one low-risk, reversible use case behind explicit configuration and budget | Human-approved rollout, fallback/abstention, kill switch, alerting, rollback and independent review |
| P5 — ARMS projections | Expose existing skills, routines, apps, artifacts and memory maps through the operator UI only where useful | UI reads canonical records; actions are permission-checked and audited; no duplicate source of truth |
| P6 — feedback governance | Add reviewed skill/memory/routine improvement proposals based on observed corrections and repeated work | Versioned proposals, provenance, owner approval, regression tests and rollback |

### Priority order

For this engineering template, start with:
1. Skill selection from a bounded registered candidate set.
2. Model-route recommendation after deterministic eligibility filtering.
3. Issue/PR/email triage into review queues.
4. Documentation and code-reference candidate ranking.
5. Meeting/action-item classification where transcripts are already authorized.

Defer customer churn, social buyer identification, competitor scraping, browser feed filtering, image understanding and dynamic page composition until an application has a concrete owner, lawful data access, representative evaluation data and a measurable business case. These are product features, not generic software-engineering template requirements.

## 8. Skills, language support and installation decision

### 8.1 Existing reusable capabilities

The current skill catalog already provides the relevant general-purpose building blocks:

- `technology-stack-discovery`: inspect actual project technology and evidence.
- `application-platform-architecture`: compose product capabilities and implementation plans.
- `polyglot-application-engineering`: cross-language engineering playbooks.
- `performance-engineering`: benchmark latency, throughput and resource behavior.
- `review-loop`: independent verification and evidence.
- `grounded-rag-answering`: source-grounded retrieval and answer handling.
- `claude-ultra-efficiency` and routing documentation: cost-aware model/skill operation.
- Existing Jev schemas and provider contracts: decision-engine integration reference.

No additional programming language is justified by these videos. Decision-model calls are provider/API integrations, not a new language. Reuse the current language evidence model in `docs/technology-capability-map.md`; a language or framework becomes supported only when its playbook, examples, tests, runtime evidence and support boundaries exist.

The current reusable skill set covers JavaScript/TypeScript/Node.js, Bun/Hono, NestJS, React/Next.js/Nx, PHP/Laravel/Yii2/Phalcon, Go guidance, Python application engineering (`python-engineering`) and Java/JVM engineering (`java-engineering`). Java skill availability does not imply Kotlin support. C#/.NET, Rust, Ruby and Elixir remain candidate vocabulary unless a maintained skill/profile and validation evidence exist. A model API being able to generate code in a language does not establish reusable engineering support.

### 8.2 New skill decision

**Do not add or install a new skill solely for this transcript.** The reusable procedures are already split across decision-engine contracts, technology discovery, performance engineering, review-loop, memory/retrieval and routing guidance. A new `decision-model-engineering` skill should be considered only after multiple real integrations demonstrate stable repeated procedures not covered by these owners.

Do not install third-party skills or plugins from the transcript: no exact upstream skill source, version, license or required permission set was supplied. Evaluate any future candidate against the repository's skill/plugin governance before adoption.

### 8.3 Local Brain/AI installation boundary

The public template repository is not the user's private Brain. This authoring pass did not have access to `/home/sadad/Workstation/Brain/AI`; therefore no local skill installation, file inspection or filesystem change is claimed.

After this document is reviewed and merged, the local Brain can consume the public template's selected reusable skills through the existing installer. Install only the task-relevant skills, and keep personal knowledge, private routines, credentials, usage logs and project data outside this generic repository.

## 9. Risks and failure handling

| Risk | Required mitigation |
|---|---|
| Confidence treated as accuracy | Held-out evaluation, calibration analysis, explicit abstention and threshold review |
| Closed-set categories miss the right answer | Include unknown/other/review options and test out-of-distribution examples |
| Provider alias changes | Dated provider catalog snapshot, pinned policy version, compatibility tests and re-evaluation |
| API latency/cost changes | Measure P50/P95 and cost per successful workflow; cap requests and budgets |
| Private data leaks to external decision API | Minimize and redact evidence; explicit provider/data policy and retention review |
| Self-improving skill drift | Human-reviewed proposals, version control and regression suite |
| Passive routines create noise or consume quota | Quiet-by-default behavior, budgets, idempotency, rate limits and disable controls |
| Micro-app becomes a second source of truth | Read/write through canonical APIs; event-derived views and audited commands |
| Agent performs an irreversible action from a classification | Deterministic authorization and human approval; decision result is never an approval token |

## 10. Acceptance checklist

- [ ] Existing decision-engine, routing, skill, memory, routine and app owners are reused.
- [ ] Jev System One and Decisions API transports remain distinct.
- [ ] OpenAI Decisions API is treated as a separate provider adapter with its own schemas and fixtures.
- [ ] Decision model output is advisory and cannot grant authority.
- [ ] A held-out, multilingual golden dataset and evaluation report exist before production routing.
- [ ] Low-confidence, unknown and out-of-scope inputs reach an explicit review path.
- [ ] Latency and cost are measured end-to-end; video marketing claims are not treated as baselines.
- [ ] ARMS maps to existing platform authorities without new duplicate services.
- [ ] Skills, routines, memory and apps have versioning, provenance, budgets and rollback where applicable.
- [ ] Language support remains evidence-gated; no unsupported language is claimed.
- [ ] Local Brain/AI changes are performed only in the actual local environment with an explicit installation plan.
- [ ] Independent review and human approval precede any consequential rollout.

**Current delivery status:** this document is a design/adoption specification only. No OpenAI Decisions adapter, live Jev runtime adapter, production routing, routine scheduler, micro-app, local Brain installation or production rollout is implemented or verified by this change.
