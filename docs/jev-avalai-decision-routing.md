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
