# AI Runtime Routing and Efficiency

## Purpose and repository boundary

This work combines the Claude Ultra efficiency plan, model/skill-routing research, cross-provider handoff requirements, and the reusable project-template system.

This repository remains the **reusable distribution plane**: contracts, schemas, registries, provider adapters/examples, capability packs, skills, and safe installation. It must not become a product-specific runtime checkout. Live session orchestration, credentials, usage databases, dashboards, and remote workers belong to the separate AI Coding Hub runtime. Project-specific commands and telemetry remain in each target project's checkout.

The existing project-template engine is the source of truth for project archetypes and bootstrap. Reuse `installer/project.py`, `installer/manage.py`, `registry/project-templates.json`, and provider projections. Do not add a second template catalog, installer, or pack copy engine.

## Operating constraints

- Default execution is **one Claude Ultra subscription/runtime**. Do not silently switch to paid API billing.
- Model choice is a routing decision, not an agent role. Keep requested model, selected model, and actual model reported by the runtime distinct.
- Route Haiku to exploration and low-risk bounded tasks; Sonnet to normal implementation; Opus to architecture, security, high-uncertainty work, and difficult review.
- Fable is disabled until the installed Claude CLI/runtime explicitly confirms that model identifier and availability.
- External/company providers may be enabled for an individual task or handoff, but are opt-in. Paid API usage requires explicit approval and a declared budget. No unapproved fallback or provider substitution.
- Start with at most two concurrent workers. Raise to three only after controlled benchmark evidence; enforce a hard configured ceiling.
- Maximum two retries per task by default. Escalation must be deterministic, reason-coded, and visible.
- Git worktrees isolate task writes. Workers receive disjoint owner-file scopes; overlapping work is serialized.
- Agents may propose patches and PRs. Merge, release, deployment, destructive actions, secret access, and budget expansion remain human-approved.
- Preserve cache reuse; avoid repeated repository exploration; retrieve only relevant context and skills.
- Do not claim that subscription allowance equals API-equivalent cost. Track measured runtime usage, modeled API-equivalent estimates, and subscription allowance as separate quantities.

## Routing research synthesis

The prior research review covered MindStudio model-routing articles, NHI skill-routing glossary, GitHub skill-routing topic, aihero.dev/skills, skills.addy.ie, TypingMind routing, skillsrouter.sh, Hugging Face paper 2603.22455, and Brian Jenney's Medium discussion.

The resulting design is hybrid:
1. Classify the task by subject/domain, complexity, risk, scope, uncertainty, and verification strength.
2. Retrieve candidate skills by task/domain and rerank by relevance, compatibility, trust, and expected utility.
3. Select a model from a capability registry using task requirements and runtime availability, not hard-coded provider names in agent roles.
4. Execute with bounded permissions and worker concurrency.
5. Validate outputs, record evidence, and escalate when validation fails or uncertainty/risk crosses policy thresholds.

Research sources are design inputs, not proof of coding-performance improvements. External provider/model capabilities must be verified against the actual runtime before they are enabled.

## Model routing policy

| Task class | Default model | Examples | Escalation |
|---|---|---|---|
| Explore / classify / summarize | Haiku | repository reconnaissance, docs lookup, bounded extraction | Sonnet when implementation judgment is needed |
| Standard engineering | Sonnet | React/TypeScript, API integration, tests, refactors | Opus for architectural ambiguity, security, or repeated validation failure |
| High complexity / risk | Opus | architecture, Nx boundaries, security review, difficult debugging | Human decision if policy or acceptance criteria remain ambiguous |
| Exceptional | Fable disabled | Reserved only if runtime confirms support and an explicit policy enables it | No automatic selection |

The router must emit an explanation and confidence. Low confidence, missing capability evidence, incompatible provider, exhausted retry budget, or failed verification must stop or escalate; never silently downgrade safety or switch to a billable provider.

## Canonical telemetry and data model

The runtime event ledger should be append-only and task-correlated. SQLite is acceptable for local prototypes; PostgreSQL is the target durable store for concurrent shared runtime state. OpenTelemetry-compatible traces and optional Langfuse export may be used, but neither replaces canonical event records.

Required event families:
- task: task identity, project, scope, acceptance criteria, parent/dependency IDs;
- routing decision: features, policy version, candidate models, selected model, reason codes, confidence;
- model call: requested, selected, and actual model; provider; session/run; measured input/output/cache tokens; latency; status;
- skill: retrieved candidates, selected skill/version, relevance and outcome;
- execution: worker/worktree identity, concurrency, changed files, start/end, exit codes;
- quality: tests, lint/typecheck, review findings, rework, intervention, regression;
- budget: subscription allowance observations, actual billable API charges when applicable, and clearly labeled API-equivalent estimates.

Never store prompts, source contents, secrets, or private Brain material in analytics events by default. Apply redaction, retention, and access policy before exporting traces.

## Provider handoff contract

A task may move between providers or companies only through an explicit handoff package containing:
- `task.json`
- `requirements.md`
- `architecture.md`
- `current-state.md`
- `decisions.md`
- `git-diff.patch`
- `validation-results.json`
- `relevant-files.json`

The package records source provider/model/session, destination provider/model, allowed scope, redaction status, artifact hashes, and approval reference. Handoff is not permission to expose credentials or unrelated project context. The receiving agent must verify patch base, file scope, and validation evidence before applying anything.

## Efficiency goals and measurement

Historical baseline supplied for planning: 10.27B total tokens, 9.97B cache reads (97.1%), 173.17M input tokens, 36.94M output tokens, and $1,826.55 API-equivalent estimate. Treat this as a historical snapshot, not a live account balance or verified subscription allowance.

Targets to validate against a reproducible baseline:
- 25% fewer measured tokens per successful task;
- approximately 33% higher throughput, measured as successful tasks per unit time;
- at least 85% first-pass validation success;
- 50% fewer duplicate exploration actions;
- 30% fewer unnecessary escalations.

Report token usage per successful task, completion time, first-pass tests, intervention rate, rework, regression rate, routing accuracy, escalation rate, cost per successful task (only where actual billable cost exists), and P50/P95 latency. Segment results by task class, model, provider, and project.

Do not present targets as achieved results. Use controlled single-agent versus multi-agent runs, fixed task sets, repeated trials, and confidence intervals. Record environment, model version, prompt/skill versions, cache state, and run count.

## Delivery phases

This workstream has **11 phases**. Status is based on repository artifacts, not inferred runtime readiness.

| Phase | Scope | Status |
|---|---|---|
| 1 | Repository audit, architecture boundary, requirements synthesis | Complete |
| 2 | Usage/event telemetry schemas and data ownership | Contract implemented; collectors planned |
| 3 | Capability registry and deterministic routing policy | Policy contract implemented; runtime router planned |
| 4 | Claude Code runtime adapter and measured usage collection | Planned |
| 5 | Skill retrieval, context packaging, deduplication, cache-aware optimization | Planned |
| 6 | Bounded agent orchestration, retries, worktree isolation | Planned |
| 7 | Cross-provider handoff package and explicit opt-in adapter interface | Handoff contract implemented; adapters planned |
| 8 | Budget and allowance accounting with approval gates | Planned |
| 9 | Reproducible benchmark/evaluation harness | Planned |
| 10 | Observability and dashboard views | Planned |
| 11 | Security review, provider compatibility, acceptance and release | Planned |

**Contract milestone progress: 4/11 (36.4%)** for phases 1, 2, 3, and the handoff-contract portion of phase 7. This is a count of phase artifacts, not effort-weighted completion. **Runtime implementation progress: 0/11 phases with a production runtime claim**; collectors, router execution, adapters, orchestration, and dashboard still require implementation and evidence.

## Existing project-template workstream

Project templates remain a separate six-phase track under Global Brain B7:
- P1–P4 (schema/catalog, discovery/planning, safe bootstrap, provider projections) are implemented in the existing stacked template PR #10.
- P5 (template upgrades/drift/migrations/rollback) and P6 (cross-stack/provider evaluation and release) remain planned.

This workstream consumes that engine; it does not duplicate it. The new routing policy and telemetry contracts can later be referenced by an AI-native project template once runtime capabilities and safe install mappings are implemented.

## Related research and implementation references

- [MindStudio model routing](https://www.mindstudio.ai/blog)
- [NHI skill routing glossary](https://nhi.ai/)
- [GitHub skill-routing topic](https://github.com/topics/skill-routing)
- [AI Hero skills](https://aihero.dev/skills)
- [Skills](https://skills.addy.ie/)
- [TypingMind routing](https://www.typingmind.com/)
- [SkillsRouter](https://skillsrouter.sh/)
- [Hugging Face paper 2603.22455](https://huggingface.co/papers/2603.22455)
- [Brian Jenney — routing discussion](https://medium.com/)

These links are starting points from the prior research review; confirm exact article versions and claims before treating them as authoritative benchmark evidence.


## Typed decision-engine integration

The AvalAI Jev decision-engine contract is documented in [docs/jev-avalai-decision-routing.md](jev-avalai-decision-routing.md). It provides advisory task-class, complexity, risk, execution-shape, and evidence-sufficiency signals to this existing routing policy. It does not replace deterministic model eligibility, the subscription-first default, the usage gate, human approval, or the existing model/skill router. The first implementation slice is an offline-validated System One contract; runtime transport, router integration, benchmark, and supervised rollout remain separate phases.
