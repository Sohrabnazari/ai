# Model and skill routing observability

Status: observability requirements for the AI Coding Hub. This repository defines the contracts and operator views; trace storage, ingestion, alerting and dashboard runtime belong to the separate Hub.

## Required trace shape

~~~mermaid
flowchart TD
  T[Task] --> D[Routing decision]
  D --> A[Run attempt]
  A --> G[Agent invocation]
  G --> M[Model calls]
  G --> S[Skill loads]
  G --> X[MCP and tool calls]
  A --> V[Verification results]
  V --> Q[Evaluation and human feedback]
  Q --> E[Task evidence reference]
~~~

A task can have multiple decisions; a decision can dispatch one or more attempts; an attempt can contain multiple agent invocations and model/tool calls. Retries are new attempts, not overwritten rows. This is required to explain multi-agent workflows and escalation accurately.

## Event families

| Event | Required data | Purpose |
|---|---|---|
| task.received / task.started / task.completed | task, project, actor, timestamps, status | Task lifecycle correlation; task state remains Engineering OS-owned |
| routing.classified | classifier version, domain, task type, difficulty vector, risk, confidence | Explain classification |
| routing.decision | policy version, candidates, exclusions, selected route, reasons, override | Explain model choice |
| skill.routing_decision | registry version, candidate skills, selected skills, reasons, budget | Explain capability selection |
| skill.loaded / skill.load_failed | skill ID/version/hash, source scope, token estimate, outcome | Distinguish selected from actually loaded |
| run.started / run.completed / run.failed | attempt, parent attempt, provider/runtime/model/account alias, config hash | Reconstruct execution |
| model.call | requested and actual model, provider request ID, usage and duration | Attribute actual model usage |
| tool.call | tool/MCP name, policy grant, duration, outcome | Tool observability without secret payloads |
| verification.completed | check ID, command reference, exit code, artifact reference | Evidence-based quality |
| escalation.created | reason, prior attempt, next route, budget remaining | Understand retries and cost overhead |
| evaluation.scored | evaluator/version, metric, score, evidence reference | Compare routes and policy versions |
| approval.decided | actor, action hash, decision, timestamp | Audit consequential actions |

## Stable correlation attributes

Required on every span/event where applicable:
- `ai.task.id`, `ai.project.id`, `ai.initiative.id`;
- `ai.routing.decision_id`, `ai.routing.policy_id`, `ai.routing.policy_version`;
- `ai.run.id`, `ai.run.attempt`, `ai.run.parent_attempt_id`;
- `ai.agent.profile_id`, `ai.agent.role`, `ai.agent.profile_version`;
- `ai.provider.id`, `ai.provider.adapter_version`, `ai.runtime.id`;
- `ai.model.requested`, `ai.model.actual`, `ai.model.version`, `ai.account.alias`;
- `ai.task.domain`, `ai.task.type`, `ai.task.difficulty`, `ai.task.risk`;
- `ai.skill.id`, `ai.skill.version`, `ai.skill.content_hash`;
- `ai.verification.check_id`, `ai.verification.status`.

Do not use raw prompts, user identifiers, repository secrets, file contents or arbitrary tool arguments as metric labels. High-cardinality identifiers belong in traces/logs, not metric dimensions.

## Core dashboard views

1. **Routing overview:** task volume, route distribution, successful completion, escalation and failure rates, p50/p95 completion latency, usage coverage.
2. **Task-to-model explorer:** searchable task list with decision timeline, selected and actual model, account alias, skills, tool calls, verification, retries and final evidence.
3. **Decision inspector:** classification, candidate models, eligibility/exclusion reasons, scores, selected route, policy version, manual override and confidence.
4. **Model comparison:** quality and completion by domain/difficulty/risk, latency percentiles, failure/escalation rates and usage completeness. Avoid raw overall rankings that hide task-mix differences.
5. **Skill analytics:** considered/selected/loaded counts, load failures, relevance feedback, token/context footprint, conflict and stale-version rates.
6. **Cost and quota:** provider-reported usage, subscription quota consumption, API charges and estimates shown as distinct series. Unknown values remain unknown.
7. **Policy experiments:** baseline versus shadow/canary policy, sample sizes, confidence intervals, quality deltas, cost/latency deltas and rollback status.
8. **Runtime health:** provider availability, CLI version, adapter errors, timeouts, cancellation, queue delay and worker health.

## Recommended metrics

| Metric | Definition |
|---|---|
| task_success_rate | Tasks meeting acceptance and required verification gates / terminal tasks |
| route_quality_rate | Human/evaluator-accepted results by domain, task type, difficulty and risk |
| escalation_rate | Tasks with at least one escalation / routed tasks |
| retry_rate | Additional attempts / initial attempts |
| cost_per_success | Attributable measured or estimated cost / successful tasks, with basis shown |
| usage_coverage | Model calls with provider-reported usage / model calls |
| skill_precision_at_k | Relevant selected skills / selected skills in reviewed samples |
| skill_load_success | Successfully loaded skills / selected skills |
| p50/p95_latency | Percentiles by task, attempt and model call |
| policy_regression_rate | Golden tasks failing under candidate policy / evaluated golden tasks |

Do not treat model self-reported completion as task success. Success requires Engineering OS terminal state plus configured verification and acceptance evidence. Report human review separately from automated checks.

## Cost accounting

Store separate fields for:
- subscription usage/quota reported by provider;
- API tokens and charges reported by provider;
- estimated API-equivalent cost using a versioned price source;
- internal allocation estimate for subscription usage, if the operator chooses to calculate one.

Each value must include source, basis, currency, timestamp and confidence. Subscription monthly fees are not per-task provider-reported costs. Do not add an estimated per-token amount to actual subscription expenditure. Do not infer missing token usage from elapsed time.

## Alerts and operational thresholds

Thresholds should be configurable per project/provider and calibrated from baseline data. Initial alert candidates:
- provider/runtime error or timeout rate exceeds baseline;
- unexpected model/account fallback or actual model differs from requested route;
- escalation or retry rate increases materially;
- usage capture drops below configured coverage;
- p95 latency or queue wait exceeds SLO;
- cost/budget ceiling approached;
- verification failure or quality regression on a canary policy;
- provider CLI version drifts outside tested compatibility range.

Alerts should link to the trace and immutable run record. Do not auto-change routing policy solely because an alert fires.

## Backend guidance

- Instrument the Hub adapters and orchestrator with OpenTelemetry.
- Use one trace per task execution chain and child spans for classification, retrieval, model/tool calls, skills and verification.
- Export traces to Langfuse or Phoenix after checking retention, access control, deployment and cost requirements.
- Keep Engineering OS task state and Hub run/usage/audit records in their canonical stores; observability backends are query/analysis surfaces.
- Use Prometheus/Grafana only when operational metrics and alerting justify them; do not introduce a second event database to mirror task state.
- Instrument native Claude Code and Grok CLI adapters directly. An API proxy does not automatically observe independent subscription-authenticated CLI processes.
- Capture provider-reported usage when exposed; mark unavailable fields explicitly. Never fabricate token/cost values.

## Privacy and retention

Default to metadata-only traces. Redact secrets, auth headers, environment variables, private file contents and sensitive prompt/tool payloads before export. Apply project-level authorization to traces and artifacts. Configure retention by data class and make deletion behavior consistent with source-of-truth records.
