# Orchestration dashboard specification

This repository currently distributes shell templates, instructions and skills; it does not contain a running web application. This directory defines the dashboard contract and sample data for a later implementation phase. Do not describe this specification as a live dashboard.

## Views

1. **Overview:** active tasks, queued tasks, failed tasks, approvals waiting, subscription spend and current phase progress.
2. **Agent activity:** Claude/Grok assignments, session state, task duration, retries, provider errors and concurrency.
3. **Kanban:** backlog, explore, plan, implement, test, review, PR, done and blocked.
4. **Cost and usage:** subscription invoice spend separated from imported token/cost-equivalent estimates.
5. **Quality:** test/lint/typecheck/build outcomes, review findings, escaped defects and rework.
6. **Approvals and audit:** who approved what, policy mode, timestamp, branch, commit and evidence.
7. **Project health:** worktree status, branch drift, dependency graph and CI status.

## Required charts

- Weekly imported token usage (input, output, cache create, cache read).
- Weekly reported cost-equivalent from the user's CLI tracker.
- Fixed subscription spend: $50/month (Claude Pro $20 + Grok $30), shown separately from token-equivalent costs.
- Tasks by provider and lifecycle status.
- Success rate and median completion time by task category.
- Cost per successful task only when task count and task outcome data exist.
- Phase completion using size-weighted ticket status weights from the existing review-loop board.

## Data semantics

- `subscription_spend_usd`: actual billed subscription amount entered/imported by the user.
- `reported_cost_equivalent_usd`: value from a usage export; not a subscription invoice and not necessarily money paid.
- `tokens`: imported counters, preserving cache read separately.
- `successful_tasks`: count of tasks with verified evidence and required checks passed.
- Missing provider telemetry is `null` / `unknown`, never fabricated as zero.
- Do not infer per-task cost from weekly totals without a reliable task-to-usage attribution record.

## Privacy

Never ingest browser cookies, subscription session tokens, API keys, prompt bodies or repository secrets into dashboard analytics. Store only operational metadata and user-approved usage exports. Redact paths if they reveal private directory names.
