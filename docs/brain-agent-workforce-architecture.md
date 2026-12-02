# Brain Agent Workforce, Learning, and Content Architecture

Status: Phase 10 contract and workflow design. This is a reusable distribution contract, not a deployed Brain runtime.

## Purpose

Define a provider-independent, bounded agent workforce that turns authorized sources into reviewed knowledge, learning journeys, and publication-ready content. The design is inspired by specialist-team orchestration patterns, but does not reproduce a fixed number of always-running bots.

## Repository and runtime boundaries

- This repository owns agent role contracts, workflow definitions, schemas, fixtures, validation, and reusable templates.
- Global Brain owns personal/global knowledge records and source content in its private storage.
- Project repositories own Project Brain documents and project-specific observations.
- Engineering OS owns task state, dependencies, ownership claims, approvals, and evidence.
- AI Coding Hub owns model/provider routing, sessions, immutable run attempts, budgets, tool policy, and orchestration runtime.
- Workers execute bounded tasks; they do not own knowledge, task, or approval state.
- No personal notes, private exports, credentials, or runtime database records belong in this public repository.

## Architecture

```mermaid
flowchart TB
  USER[Operator / Learner] --> UI[Brain interface]
  UI --> ORCH[Workflow orchestrator]
  ORCH <--> REG[Agent registry and capability contracts]
  ORCH <--> CTX[Authorized context resolver]
  ORCH --> KNOW[Knowledge workflow]
  ORCH --> LEARN[Learning workflow]
  ORCH --> CONTENT[Content workflow]
  KNOW --> SOURCES[Immutable source records]
  KNOW --> ITEMS[Knowledge items and provenance]
  LEARN --> CURRICULUM[Learning journey and assessments]
  CONTENT --> BRIEFS[Content briefs and channel drafts]
  KNOW --> REVIEW[Approval and quality gates]
  LEARN --> REVIEW
  CONTENT --> REVIEW
  REVIEW --> HUMAN[Human decision]
  HUMAN --> STORE[Canonical Brain / project-owned storage]
  HUMAN --> PUBLISH[Explicitly approved publisher]
  OS[Engineering OS] <--> ORCH
  HUB[AI Coding Hub] <--> ORCH
```

The diagram describes logical ownership and flow, not deployed services.

## Agent organization

Agents are logical capabilities. They may be executed by the same model/runtime with different contracts. Do not create one always-on process per role unless measured throughput or isolation requirements justify it.

| Department | Agent | Responsibility | Default permission |
|---|---|---|---|
| Management | coordinator | Decompose requests, select workflows, track dependencies | Orchestration only |
| Research | researcher | Discover and compare sources | Read-only |
| Knowledge | knowledge-extractor | Extract concepts, claims, and source links | Draft output only |
| Knowledge | knowledge-curator | Propose canonical notes and relationships | Draft output only |
| Quality | knowledge-validator | Check provenance, contradictions, duplication, and claims | Read-only |
| Learning | skill-gap-analyst | Compare goals with evidenced skills and prerequisites | Read-only |
| Learning | learning-architect | Create sequenced curricula and practice plans | Draft output only |
| Learning | tutor | Explain concepts and guide exercises | No canonical writes |
| Learning | assessor | Create and evaluate assessments against rubrics | Draft assessment/evaluation |
| Learning | progress-analyst | Recommend roadmap changes from verified evidence | Draft recommendations |
| Content | content-strategist | Identify audience, angle, channel, and content opportunity | Draft brief |
| Content | content-writer | Produce channel-specific drafts from approved knowledge | Draft output only |
| Quality | editorial-reviewer | Fact-check claims, attribution, tone, and originality | Read-only |
| Production | visual-brief-designer | Create visual/storyboard specifications | Draft specification |
| Distribution | publisher | Publish an approved immutable content revision | Explicit action approval |

## Orchestration rules

1. The coordinator delegates structured tasks; agents do not negotiate unrestricted agent-to-agent instructions.
2. Every task has a stable ID, input contract, output contract, source references, scope, budget, timeout, and permitted tools.
3. Context is assembled just in time. Agents receive only authorized, relevant knowledge, not the entire vault.
4. Authorization and scope filtering happen before retrieval, ranking, summarization, or embedding lookup.
5. Agent outputs are proposals. They do not silently change canonical knowledge, learning progress, task state, or external platforms.
6. Use deterministic code for hashing, deduplication, metadata validation, path checks, state transitions, and permission enforcement.
7. Retries create immutable run attempts. Failed attempts and prior outputs remain auditable.
8. A workflow is resumable from persisted step state; model context is not the workflow database.
9. A model/provider is selected by policy at execution time. Role definitions must not hardcode a vendor or model name.
10. Record model/provider, prompt/contract version, tool calls, source IDs, budget, timing, and output hashes for each run.

## Canonical data flow

### A. Research to knowledge

1. Accept a URL, repository, document, conversation export, or user observation.
2. Create an immutable source record with canonical locator, capture time, content hash, scope, sensitivity, and license state.
3. Deduplicate by canonical locator and content hash within the authorized scope. Same content in different scopes must not collapse access boundaries.
4. Extract concepts and claims with links to source spans or locators.
5. Validate provenance, contradictions, freshness, sensitivity, and license restrictions.
6. Create a draft knowledge item and proposed links.
7. Require review before changing a canonical verified item or promoting project/private knowledge to global scope.

### B. Knowledge to learning journey

1. Capture a learning goal, target proficiency, constraints, and available time.
2. Compare the goal with verified knowledge and evidence-backed skills; mark unknowns rather than assuming mastery.
3. Build prerequisite-aware modules with measurable outcomes, resources, exercises, and assessment rubrics.
4. Require the learner to complete practical work; reading or generated summaries alone do not establish proficiency.
5. Record assessment evidence and progress as separate events.
6. Recommend changes to the journey; do not silently rewrite goals or mark modules complete.

### C. Knowledge to content

1. Select only verified knowledge or explicitly labelled provisional material.
2. Create a content brief with audience, objective, angle, channel, source knowledge IDs, and factual claims.
3. Generate platform-specific drafts from the same approved knowledge base.
4. Run factual, attribution, privacy, license, originality, and voice checks.
5. Require human approval of the exact revision before publishing.
6. Bind publication approval to the immutable content revision hash; edits invalidate approval.
7. Record the published URL and timestamp as evidence. Never claim a draft was published.

## Approval policy

| Action | Default policy |
|---|---|
| Search public sources | Allowed within configured source policy |
| Read authorized Brain/project context | Allowed after scope filtering |
| Create draft source/knowledge records | Allowed in staging |
| Modify verified canonical knowledge | Human approval |
| Promote project/private knowledge to global | Explicit human approval plus sanitization |
| Mark learning module complete | Evidence-backed learner/assessor decision |
| Generate content drafts and visuals briefs | Allowed in draft workspace |
| Publish, schedule, reply, or send DMs | Explicit approval for exact payload/revision |
| Change external account settings or delete content | Separate explicit approval |

## Quality and provenance requirements

- Distinguish source facts, independently verified facts, inference, and personal experience.
- A repository or article discovery is not evidence that the user implemented it.
- Every public factual claim must link to supporting source/knowledge IDs.
- Preserve original source metadata and content hash; transformations create new records.
- Do not copy copyrighted source text into derivative posts beyond permitted quotation.
- Never put private, sensitive, or project-restricted information into public content without explicit review.
- Keep raw imports, generated summaries, verified knowledge, and published content as separate lifecycle states.

## Delivery phases

| Phase | Scope | Acceptance evidence |
|---|---|---|
| 10.1 | Agent registry and role contracts | Schema-valid registry, least-privilege roles, provider-neutral model policy |
| 10.2 | Durable workflow contracts | Research-to-knowledge, learning, and content workflow definitions with dependency validation |
| 10.3 | Learning journey contract | Prerequisites, outcomes, resources, exercises, assessment, and evidence fields |
| 10.4 | Content lifecycle contract | Source-linked briefs, channel variants, editorial review, revision-bound publication approval |
| 10.5 | Evaluation and governance | Fixtures and validators for scope leakage, unsupported claims, approval bypass, and state integrity |
| 10.6 | Runtime vertical slices | Implement in the private Brain/OS/Hub runtime after service boundaries and storage are selected |

## Explicit non-goals for this repository

- No live agent server, scheduler, vector database, publishing credentials, social platform API, or personal Brain data.
- No automatic publishing or engagement actions.
- No fixed requirement for 15 or 25 independent model processes.
- No claim that schemas or workflow definitions equal a running product.
- No duplicate task, approval, session, or run database alongside Engineering OS and AI Coding Hub.

## Operational success metrics

Measure workflow outcomes, not number of agents:

- source-to-knowledge acceptance rate and duplicate rate;
- percentage of knowledge claims with traceable provenance;
- retrieval relevance and unauthorized-result count (target: zero);
- learning module completion backed by practical evidence;
- assessment score change and time-to-proficiency;
- content factual correction rate and human approval rate;
- publication failures and approval/hash mismatch count (target: zero);
- token/cost/latency per accepted knowledge item, completed module, and approved content asset.
