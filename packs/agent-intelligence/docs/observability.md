# Agent observability contract

Metrics are derived from the AI Coding Hub's existing append-only UsageEvent and AuditEvent sources. This pack must not introduce a second usage ledger or task database.

## Required dimensions

Project, task, immutable run attempt, agent ID/profile version, workflow ID/version, provider, model, worker, and time window. Every aggregation must preserve project/task authorization.

## Minimum metrics

| Metric | Meaning |
|---|---|
| Run success/failure rate | Terminal outcomes by agent, workflow, provider, and model |
| Retry rate | New attempts created after a failed or interrupted attempt |
| p50/p95 latency | Wall-clock duration for runs and workflow steps |
| Token usage | Input/output tokens attributed to immutable run attempts |
| Estimated cost | Provider-reported or estimated cost with currency and pricing provenance |
| Budget utilization | Consumed versus approved budget |
| Review rework rate | Changes returned for rework by independent review |
| Policy denials | Tool, filesystem, network, and secret access denials |
| Approval wait time | Time spent waiting for plan or action-bound approval |
| Ownership conflicts | E3 lease conflicts and fencing-token rejections |
| Context efficiency | Estimated/actual tokens, truncation, and source inclusion |
| Duplicate work | Repeated work detected by task/path/artifact correlation |

## Event fields

The Hub should retain event ID, timestamp, correlation ID, project/task/run IDs, attempt number, agent profile ID/version/hash, workflow ID/version, provider/model/runtime version, context manifest reference, request ID, input/output tokens, cost/currency/source, duration, terminal status, retry parent, artifact references, verification evidence, review outcome, and policy decision reference.

## Privacy and integrity

- Usage events are append-only and reconciled against provider request IDs where available.
- Retries create new run attempts; never overwrite a previous attempt's metrics.
- Do not store credentials, secret values, or raw private Brain content in telemetry.
- Do not put prompts or code contents in metric labels.
- Metrics are derived views; source events remain authoritative.
- A dashboard is deferred until stable run, approval, and usage records exist.
