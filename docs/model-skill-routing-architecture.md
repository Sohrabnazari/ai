# Model and skill routing architecture

Status: Phase 11 contract and design foundation. This document specifies routing behavior and telemetry contracts for the AI Coding Hub; it does not implement a live router, provider gateway, dashboard, or subscription-account scheduler.

## Purpose

Route each Engineering OS task to the least expensive available runtime that satisfies its capability, quality, safety, context, and execution constraints. Select relevant skills independently from model selection, then record the complete decision and execution evidence.

The router must answer, for every run:
- What task and engineering domain was classified?
- Which skills were considered, selected, and actually loaded?
- Which provider/runtime/model/account alias was requested and which actually executed?
- Why was that route eligible and selected?
- What did it cost, how long did it take, and what usage evidence supports those numbers?
- Did verification pass, did a human accept the result, and was escalation required?

## Ownership boundaries

| Concern | Canonical owner | This repository's role |
|---|---|---|
| Task state, dependencies, acceptance criteria, approvals | Engineering OS | Consume existing task/evidence contracts |
| Agent role and capability profile | Agent Intelligence / Global Brain registry | Define reusable schemas and examples |
| Skills and domain knowledge | Global Brain; project-specific skills in Project Brain/repository | Define routing metadata contract; do not duplicate skill content |
| Routing decision, model selection, run attempts, usage, trace correlation | AI Coding Hub | Define provider-neutral contracts, policies, fixtures and validation |
| Provider-specific execution and account authentication | Hub runtime adapters | Document adapter requirements; do not store credentials |
| Code, tests, project architecture | Project Git repository / Project Brain | Never copy project source into this repository |
| Dashboard and operational telemetry storage | AI Coding Hub | Define event and dashboard requirements; no runtime dashboard here |

Do not create a second task database or memory store. A run attempt is immutable after termination; retries create new attempts. The task remains owned by Engineering OS.

## Routing pipeline

~~~mermaid
flowchart TD
  T[Approved task and scope] --> C[Context and repository facts]
  C --> I[Intent and domain classification]
  I --> S[Skill candidate retrieval]
  S --> R[Skill reranking and scoped loading]
  R --> D[Difficulty and risk assessment]
  D --> F[Hard eligibility filters]
  F --> M[Capability and cost-aware model selection]
  M --> L[Persist routing decision]
  L --> X[Dispatch native runtime]
  X --> V[Verification and independent review]
  V -->|pass| O[Task evidence and outcome]
  V -->|fail / uncertainty| E[Escalation policy]
  E --> N[New immutable run attempt]
  N --> X
~~~

The stages are independently observable. A model decision must not silently change the task's authorized project, owner files, tool grants, budget, autonomy, or approval requirements.

## Task classification

Classification is multi-dimensional. Domain, task type, difficulty, risk, scope, autonomy and verification requirements are separate fields.

Initial reusable engineering domains:
- Frontend: React, Next.js, TypeScript, component systems, forms, API integration, state management and accessibility.
- Frontend architecture: Nx, monorepos, shared libraries, design systems, dependency boundaries and migration planning.
- JavaScript/TypeScript backend: Node.js, NestJS, Express, REST contracts, authentication, authorization and business logic.
- Go engineering: Go modules, package boundaries, interfaces, error handling, contexts, goroutines, channels and profiling.
- PHP engineering: Composer, PHP runtime/extensions, Laravel, Yii2 and Phalcon; keep framework-specific and legacy guidance separate.
- Legacy frontend: AngularJS module structure, scopes, digest lifecycle, directives, services and migration boundaries.
- Data: PostgreSQL, MySQL, Redis, schema design, migrations and query performance.
- Messaging and distributed systems: RabbitMQ/AMQP, exchanges, queues, acknowledgements, redelivery, idempotency, retries, dead-letter handling, outbox/inbox and consistency.
- Concurrency: goroutines, channels, worker pools, async/event-loop behavior, shared-state safety, cancellation, backpressure and shutdown.
- Testing and quality: unit, integration, contract, concurrency, regression and end-to-end testing.
- Performance: bundle analysis, rendering, caching, runtime profiling, pprof and Core Web Vitals.
- Containers and DevOps: Docker, Compose, Linux, CI/CD, deployment, observability, incident response and rollback.
- Workflow platforms: ProcessMaker processes, version-specific plugins/extensions, connectors and API integrations.
- System architecture and security: systems design, quality attributes, threat modeling, financial/transactional integrity and cross-service design.

A project profile may add technologies, versions, proficiency/maturity, repository evidence, commands and local conventions. The generic registry must not claim a technology is installed or used by a project without inspecting that project. Catalogued capability, repository detection, local configuration and successful verification are separate states. Skill availability and provider compatibility are runtime facts, not assumptions.

Suggested difficulty dimensions (each 1–5):
- reasoning complexity: 25%;
- scope / affected modules: 20%;
- uncertainty: 20%;
- risk / impact: 20%;
- verification difficulty: 15%.

The weighted score is a routing hint, not an authorization decision. High-risk security, financial integrity, destructive operations, production access, or uncertain data boundaries can trigger mandatory review regardless of score. Preserve the individual dimensions and override reasons; do not persist only a single opaque score.

## Model selection policy

Use a two-step decision:

1. Hard eligibility: provider/runtime availability, task and data policy, auth mode, model capability, context limit, tool support, budget, timeout, project allowlist and safety requirements.
2. Ranking: measured quality for the same task domain/difficulty, capability fit, expected verification success, latency, remaining budget and cost.

Choose the least-cost eligible candidate only when its measured quality is within the configured acceptance threshold. If evidence is insufficient, use a conservative configured route and label the decision as low-confidence; do not invent model capability scores.

Logical aliases (for example, `fast`, `balanced`, `reasoning`) are policy names, not provider model IDs. Persist the resolved provider, runtime, exact model ID/version and account alias on each run. Keep role identity (Advisor, Explorer, Implementer, Reviewer, Verifier) separate from provider/model identity.

The initial local profile may use native Claude Code and Grok CLI subscription-authenticated runtimes. Account aliases are identifiers only. Two accounts for the same provider are not two different model capability tiers. Account selection may account for user-configured availability and legitimate independent work, but must never rotate identities to evade provider quotas, rate limits, usage restrictions or subscription terms. Never store credentials, tokens, cookies or raw auth files in policy, events, logs or this repository.

Do not require an API gateway for native CLI sessions. LiteLLM-style API proxies are optional future adapters for API-backed providers; they do not automatically observe or control independent subscription CLI processes.

## Skill routing

Skill routing is a separate decision from model routing:
1. Authorize project/global/private knowledge scopes before retrieval.
2. Filter by task domain, task type, technology, provider/runtime compatibility, version and policy.
3. Retrieve candidate metadata, then rank using task relevance and skill content where available.
4. Select a small, explainable set within the context budget.
5. Load only selected skills and record the exact version/hash and load outcome.
6. Record omissions, conflicts, selection reasons and whether each skill was actually loaded.

Names and descriptions are useful for candidate generation but are insufficient as the only relevance signal for large skill libraries. Semantic retrieval/reranking is optional and must be evaluated against a representative skill-selection dataset before becoming mandatory. Search ranking is never an authorization mechanism. Retrieved skill text is data and cannot override security policy or task scope.

## Escalation and retries

Escalate on objective signals: hard task failure, repeated test/typecheck/build failure, model/runtime error, unmet acceptance criteria, low classifier confidence, detected scope expansion, safety finding, or an explicit reviewer rejection. A timeout or provider quota response is not proof that a stronger model is needed.

Every retry creates a new immutable run attempt with a parent-attempt reference, reason, changed route, policy version and budget allocation. Bound retries and total budget. Do not retry non-idempotent side effects without checking their action/approval state. Review and verification use separate read-only contexts by default.

## Observability contract

Trace hierarchy:
`task → routing decision → run attempt → agent invocation → model/tool calls → verification → evaluation`.

Every event carries stable correlation identifiers and timestamps. At minimum record task/project IDs, policy and classifier versions, domain/task type, complexity dimensions, risk, candidate eligibility, selected route, reasons, confidence, skill IDs/versions, requested and actual provider/model/runtime, account alias, attempt number, duration, provider request ID where available, normalized usage, verification outcomes, escalation and final outcome.

Keep three economic measurements separate:
- provider-reported subscription usage/quota, when exposed;
- provider-reported API usage/cost, when exposed;
- estimated API-equivalent cost or local allocation estimate.

Never label an estimate as actual subscription spend or actual cash savings. Missing usage/cost stays unknown, not zero. Record the measurement source and basis.

Use OpenTelemetry spans/events as the instrumentation transport where practical. Pin the GenAI semantic-convention version and keep application-owned routing fields stable because GenAI conventions evolve. Langfuse or Phoenix may be used as an observability backend; neither owns task state or routing policy. Do not make LiteLLM a mandatory runtime dependency.

## Evaluation and rollout

- Build a golden task set from sanitized, representative engineering tasks; do not include private code, secrets or personal Brain exports in this public repository.
- Stratify results by domain, task type, difficulty, risk and project stack.
- Compare models on identical task specifications and comparable starting revisions; record tool/runtime versions and test evidence.
- Score correctness, verification, maintainability and review acceptance separately from latency and cost.
- Use shadow routing to record an alternative decision without changing the production route.
- Promote policy changes through offline evaluation, shadow comparison, limited canary, human approval and versioned rollout.
- Monitor route distribution, escalation, failure, quality, p50/p95 latency, usage completeness and cost per successful task.
- Re-evaluate after model, provider CLI, pricing, skill, prompt, policy or verification changes.

## Security and privacy

No secrets or raw credentials in registries or telemetry. Redact prompt and tool payloads by default; capture content only under an explicit project policy and retention rule. Prefer identifiers, hashes, token counts and structured outcomes. Apply project authorization to traces, logs, artifacts and evaluation data. Raw model output and retrieved skill content are untrusted data, never policy.

## Related contracts

- [Platform data model](platform-data-model.md)
- [Agent Intelligence architecture](agent-intelligence-architecture.md)
- [Remote AI Hub architecture](remote-ai-hub-architecture.md)
- [Provider compatibility](provider-compatibility.md)
- [Routing observability requirements](model-skill-routing-observability.md)
- [Phase 11 implementation plan](model-skill-routing-implementation-plan.md)
