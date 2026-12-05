# Jev + AvalAI decision routing

Status: integration design and offline contract validation. No live AvalAI connection, production dispatcher, or measured routing accuracy is claimed.

## Purpose

Add a typed decision layer to the existing AI Native Software Engineering routing stack. Jev evaluates bounded engineering evidence and returns typed judgments. The existing deterministic router remains authoritative for model eligibility, budgets, permissions, approvals, and dispatch.

This is additive: it is not a second orchestrator, model router, task database, or agent registry.

## Existing authorities

| Concern | Canonical owner | Jev/AvalAI responsibility |
|---|---|---|
| Task identity, state, approvals | Engineering OS / task contract | Read approved task envelope |
| Agent role and capability | Agent Intelligence registry | Supply decision signals; do not redefine roles |
| Provider/model eligibility | Existing model registry and router | Supply bounded task features |
| Execution and worker lifecycle | Claude Code lead orchestrator / Hub adapters | No direct execution |
| Budget, entitlement and transport | Usage gate and cost-aware routing policy | No billing or entitlement authority |
| Evaluation and telemetry | Existing benchmark/evaluation contracts | Emit decision metadata |

Claude Code remains the lead engineering orchestrator. Existing subscription execution remains the default. AvalAI is an additional, explicitly enabled API provider. Paid API use requires approval and a task/run budget before dispatch.

## Provider surface

AvalAI exposes Jev through two distinct request surfaces:

- Native System One: POST https://api.avalai.ir/v1/systemone, using model, state, and a question-ID map.
- Decisions API: POST https://api.avalai.ir/v1/decisions, using a different input field, question array, and response format.

This first adapter standardizes on native System One and its choice, score, and noul primitives. Do not mix request fields or response assumptions between endpoints. A future Decisions adapter must be a separate transport implementation.

Keep AVALAI_API_KEY server-side. No keys, private Brain content, repository source, customer data, or raw prompts belong in this public repository or default logs.

## Decision lifecycle

1. Intake: receive canonical task envelope and identifiers from Engineering OS.
2. Evidence assembly: retrieve only authorized, task-relevant context; preserve source IDs, revisions, trust state, and scope.
3. Decision request: submit compact state plus explicit, versioned questions and rubrics.
4. Response validation: check HTTP status, JSON shape, expected answer IDs, primitive types, allowlisted choices, finite numeric ranges, and requested model identity.
5. Policy evaluation: combine validated signals with deterministic rules, capabilities, provider availability, entitlements, transport, budget, and project policy.
6. Route resolution: choose an eligible runtime or return blocked / human-review. Jev cannot select an unregistered model ID or grant capabilities.
7. Execution: Claude Code orchestrates; workers receive bounded contracts and isolated worktrees.
8. Verification: independent tests and review determine completion; builders cannot approve their own work.
9. Evaluation: record rubric version, requested alias, request ID, answer summary, route, actual runtime/model, usage/cost, and outcome where available.

Every question in one System One request evaluates the same state independently. If a later question depends on an earlier answer or newly retrieved evidence, make another request with that evidence explicitly included.

## Initial engineering rubric

| Question ID | Primitive | Output use | Application-side constraint |
|---|---|---|---|
| task_class | Choice | Map to known task category | Allowlisted labels only |
| complexity | Score | Ordered complexity rubric | Normalize only against submitted rubric length |
| risk | Score | Ordered impact rubric | High/critical invokes stricter gates |
| execution_shape | Choice | Single / research-first / bounded parallel / clarification | Scheduler checks dependencies and write scopes |
| evidence_sufficient | Noul | Evidence sufficiency signal | Calibrated thresholds; uncertainty means review |

These are independent judgments over the same evidence. Jev confidence is a model signal, not measured accuracy. Choice probability maps may be partial; preserve omitted keys and do not fill them with zero. Noul estimates the probability that one proposition is true; it does not authorize an action. Score is a probability-weighted position on the submitted zero-based ordered rubric and may be fractional.

## Routing policy

1. Reject malformed, stale, untrusted, unauthorized, or out-of-scope evidence.
2. Validate each answer against the exact request rubric.
3. Convert only allowlisted labels and rubric positions into internal features.
4. Filter candidates using measured capabilities, compatibility, availability, account entitlement, transport, and project policy.
5. Prefer existing authorized subscription execution by default.
6. Consider AvalAI or another paid API worker only when explicitly enabled, approved, budgeted, and supported by a compatible adapter.
7. Select the lowest-cost eligible route meeting measured quality thresholds; optimize cost per independently verified successful task, not token price alone.
8. Return blocked or human-review when evidence, capability, availability, budget, confidence policy, or authorization is insufficient.

Jev must never authorize shell commands, provider/model IDs, tools, permissions, worktree paths, Git operations, PR publication, merge, release, or deployment.

## Safety and operating limits

- Claude Code remains the lead orchestrator and primary advisor.
- Subscription execution is default; AvalAI API use is opt-in and requires explicit approval plus a run budget.
- Start with at most two concurrent repository writers, each in a dedicated worktree with disjoint owner-file scope.
- Existing model router, usage gate, provider adapters, and evaluation system retain ownership.
- No silent provider/model fallback, billing-mode switch, or budget expansion.
- Bound request size, timeout, retries, task budget, and escalation count. Do not retry quota exhaustion or invalid requests.
- Jev is advisory; deterministic policy and human approval govern consequential actions.
- Store hashes, scoped references, rubric versions, request IDs, and minimal answer summaries rather than raw private context by default.

## Catalog and pricing

AvalAI documentation snapshot dated 2026-10-23 maps jev-latest to Jev 1.14.0 and jev-preview to Jev 1.13.0. These are AvalAI aliases, not immutable upstream IDs. Re-check the catalog and record the observed date before changing the registry.

The same documentation snapshot lists $0.042 per million input tokens and $0.00 cached/output token rates. This is not a zero-cost request: input is billable, cache hits are not guaranteed, and current prices must be rechecked. Do not hardcode prices as runtime truth.

## Optional extension: fast skill reranking and engineering-event triage

The video demonstrates three patterns that transfer to this repository: a constrained decision model for routing, a fast choice over a bounded skill menu, and high-volume classification. Only the engineering-relevant parts belong in this generic template. Marketing claims about speed, price, or savings are not accepted as engineering evidence.

### A. Skill selection as a two-stage retrieval problem

The existing model/skill router remains canonical. Jev may be evaluated as an optional final reranker; it must not replace retrieval, authorization, compatibility filtering, or skill lifecycle management.

1. Authorize the Global Brain, Project Brain, and repository scopes before retrieval.
2. Use metadata and/or semantic retrieval to produce a small candidate set (initial experiment: 5–15 skill IDs), rather than sending the entire skill library to Jev.
3. Filter candidates by project technology evidence, provider/runtime compatibility, trust, version, policy, and task scope.
4. Ask a constrained Choice question over the remaining candidate IDs plus `none` (and, where appropriate, `clarify`). Include short, sanitized candidate descriptions and a versioned rubric.
5. Treat the answer only as a recommendation. The deterministic selector rechecks eligibility and context budget, loads the skill, and records the exact skill ID/version/hash and load result.
6. If the answer is invalid, unavailable, low-confidence under the calibrated policy, or outside the candidate set, fall back to the existing deterministic ranker or ask for human clarification. Do not silently load a non-candidate skill.

Do not ask Jev to read or semantically understand all skill files. Candidate generation remains a retrieval responsibility; Jev only makes a bounded choice from authorized candidates. Never expose private skill content or project data to an external decision provider without the existing scope, redaction, provider, and approval checks.

### B. High-volume engineering triage

Good candidate workloads are repeated, bounded decisions over events with a stable label set:

| Input stream | Example decision | Allowed downstream effect |
|---|---|---|
| Incoming engineering tickets | Frontend / backend / infrastructure / security / needs-clarification | Suggest queue and specialist; task owner remains authoritative |
| Pull-request metadata and changed-file summaries | Routine / cross-cutting / security-sensitive / needs-human-review | Recommend reviewer set; never approve or merge |
| CI failures and test logs | Test / lint / type / build / environment / flaky / unknown | Route diagnostic work; preserve raw evidence and command exit codes |
| Dependency and vulnerability alerts | Severity band / affected component / likely exploitability band | Prioritize investigation; security policy and human review govern remediation |
| Production alerts and incidents | Incident category and severity band | Suggest incident channel/owner; incident commander and runbook remain authoritative |
| Large documentation or code inventories | Known category / unknown / duplicate candidate | Queue for deterministic or human verification |

A classifier may label or prioritize work; it must not close tickets, suppress alerts, change severity records, modify code, execute commands, approve PRs, or page/notify people unless a separately authorized deterministic workflow explicitly permits that action.

### C. Output and fallback contract

- Prefer Choice for a finite, versioned label set; Score only for a clearly defined ordered rubric; Noul only for a single proposition with a calibrated interpretation.
- Always include an explicit `unknown`, `other`, or `needs-human-review` path where the domain requires it.
- Preserve the original event, source ID, timestamp, repository/project scope, and classifier/rubric version. Store the decision and provenance separately from the source record.
- Treat provider timeout, quota exhaustion, malformed output, missing answers, stale evidence, and unknown labels as unavailable/unknown—not as a negative classification.
- Use deterministic rules for hard constraints and high-consequence decisions. Jev must not create permissions or perform actions.
- Bound batch size, payload size, concurrency, timeout, retries, and spend. Do not retry quota exhaustion or non-idempotent downstream effects.
- Keep a deterministic or human-reviewed fallback. Do not make a Jev outage a blocker for ordinary coding-agent work.

### D. Evaluation before enablement

Compare the existing deterministic/LLM baseline with Jev-assisted decisions on the same sanitized, labeled cases. Include a no-decision baseline and report results by category and risk band.

Minimum measures:
- macro-F1 and per-class precision/recall for classification;
- top-1 and top-k accuracy, abstention/unknown rate, and calibration for skill selection;
- false-negative rate for security/incident triage, with stricter predeclared limits;
- p50/p90 latency, timeout/error rate, throughput, and usage completeness;
- cost per correctly classified item and cost per accepted engineering task, with measured API charges distinguished from subscription usage and estimates;
- downstream rework, missed routing, duplicate skill loads, and human override rate.

Use a held-out evaluation set, at least five valid repetitions for stochastic comparisons, pinned model alias/catalog snapshot, rubric, candidate set, prompt, and skill registry version. Run in shadow mode first: record the proposed decision without changing the live route. Promote only after a human-reviewed report meets pre-registered quality and safety thresholds. A lower token price or faster response is not sufficient if quality, calibration, or missed-critical-event rates regress.

### E. Video claims that must not become repository assumptions

The transcript's quoted speed multipliers, cost multipliers, free-output pricing, and reported savings are time-sensitive vendor claims or single-demo results. They are not verified here and must not be copied into default budgets, ROI claims, or acceptance criteria. Recheck official provider documentation and current billing terms before any API pilot. The model's constrained output shape is useful for bounded classification, not a reason to use it for open-ended architecture, code generation, implementation, or independent review.

Status: proposed optional evaluation path. No new runtime, skill, provider credential, dependency, or automatic triage action is implemented by this documentation change.

## Six-phase delivery plan

| Phase | Scope | Exit evidence | State |
|---|---|---|---|
| 1 | Provider facts, endpoint, ownership, safety | Reviewed docs and provider registry | Complete in this PR |
| 2 | Versioned schemas, fixtures, offline validators | Schema parse and positive/negative tests | Complete in this PR |
| 3 | Runtime adapter and bounded HTTP client | Mocked transport, timeout/retry/error tests | Planned |
| 4 | Rubrics and canonical router integration | End-to-end policy tests; no direct model dispatch | Planned |
| 5 | Labeled engineering benchmark and shadow mode | Accuracy, calibration, latency, cost report | Planned |
| 6 | Opt-in supervised rollout and monitoring | Approved pilot, rollback and runbook | Planned |

Progress: 2/6 phases complete (33.3%). This is contract/documentation progress, not a deployed runtime or live API verification.

## Acceptance

- [x] Endpoint ownership, responsibilities, and safety boundaries documented.
- [x] Existing task, Brain, Agent Intelligence, model router, usage gate, and orchestrator remain canonical.
- [x] System One request/response schemas and offline fixtures added.
- [x] Fail-closed offline validator and regression tests added.
- [ ] Live AvalAI request validated using an operator-provided secret outside CI.
- [ ] Runtime adapter, router integration, and benchmark completed in later phases.
- [ ] Supervised pilot approved after benchmark and security review.

## Official references

- https://docs.avalai.org/en/api-reference/systemone
- https://docs.avalai.org/en/api-reference/decisions
- https://docs.avalai.org/en/guides/decision-models
- https://docs.avalai.org/en/providers/typesafe
- https://docs.avalai.org/en/examples/decision_models_with_jev
- https://docs.avalai.org/en/news/2026-10-23-typesafe-jev-decision-models-added
